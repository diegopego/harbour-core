"""Reproduce the trust controls using only the supplied synthetic fixtures."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter_ns

mode, lab, area, root = sys.argv[1:]
lab, area, root = map(Path, (lab, area, root))
cli = area / "bin/hbci-trust"
fixtures = area / "fixtures"
source = fixtures / "provider.prg"
request = json.loads((lab / "request.json").read_text())
policy, query = area / "policy.json", area / "query.json"
records = {}
costs = {}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False))


def run(args, **options):
    start = perf_counter_ns()
    result = subprocess.run(args, check=True, capture_output=True, timeout=120, **options)
    return result.stdout, (perf_counter_ns() - start) / 1e6


def ask(label, expected, overrides=None, config=None, client=False):
    write(policy, manifest if config is None else config)
    write(query, {**request, **(overrides or {})})
    args = [cli, area, policy, query]
    raw, elapsed = run(args)
    row = json.loads(raw)
    assert row["granted"] is expected and row["certified"] is False, (label, row)
    if client:
        actual, _ = run([*sandbox, area / "client", *args])
        assert actual == raw, (actual, raw)
    records[label] = row
    costs[label] = {"process_ms": round(elapsed, 3), "bytes": len(raw)}
    return row


manifest = json.loads(run([cli, "--bind", area, lab / "manifest.json"])[0])
ask("unbound", False, config=json.loads((lab / "manifest.json").read_text()))
ask("accepted", True)
ask("capability", False, {"capability": "other"})
ask("dot", False, {"unit": "./fixtures/provider.prg"})
ask("parent", False, {"unit": "fixtures/../fixtures/provider.prg"})
ask("absolute", False, {"unit": str(source)})
(fixtures / "alias.prg").symlink_to(source.name)
ask("symlink", False, {"unit": "fixtures/alias.prg"})
os.link(source, fixtures / "hard.prg")
ask("hardlink-original", False)
ask("hardlink-alias", False, {"unit": "fixtures/hard.prg"})
(fixtures / "hard.prg").unlink()
shutil.copyfile(source, fixtures / "copy.prg")
ask("copy", False, {"unit": "fixtures/copy.prg"})
original = source.with_suffix(".original")
source.rename(original)
shutil.copyfile(original, source)
assert ask("copy-at-original-path", False)["reason"] == "physical-unit-changed"
original.replace(source)
ask("header", False, {"unit": "fixtures/shared.ch", "origin": "include"})
ask("macro", False, {"origin": "macro"})
ask("client", False, {"unit": "fixtures/consumer.prg", "consumer": "consumer"})
ask("absent-origin", False, {"origin": None})
ask("profile", False, {"profile": "other"})
ask("recipe", False, {"recipe": "other"})
ask("duplicate", False, config={**manifest, "grants": manifest["grants"] * 2})
ask("off", False, config={**manifest, "enabled": False})
ask("missing-interface", True, {"claim": "absent"})

header = fixtures / "shared.ch"
before = header.read_bytes()
header.write_bytes(before + b"\n")
ask("header-edit", False, {"changed": "shared-header"})
header.write_bytes(before)
ask("revoked", False, {"changed": "D-field-1"}, {**manifest, "grants": []})
ask("restored", True)

if mode == "all":
    sandbox = [
        "bwrap", "--unshare-all", "--die-with-parent", "--clearenv",
        "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib",
        "--ro-bind-try", "/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc",
        "--bind", area, area, "--chdir", area,
        "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", str(area),
    ]
    hbmk = root / "bin/linux/gcc/hbmk2"
    env = {"PATH": "/usr/bin:/bin", "HOME": str(area), "TMPDIR": str(area)}

    def build(label, *args):
        try:
            _, elapsed = run([hbmk, "-gtcgi", *args], cwd=area, env=env)
        except subprocess.CalledProcessError as error:
            print(error.stdout.decode(), error.stderr.decode(), file=sys.stderr)
            raise
        costs[label] = {"build_ms": round(elapsed, 3)}

    build("client-build", lab / "client.prg", f"-o{area / 'client'}", "-quiet")
    ask("accepted-client", True, client=True)
    ask("refused-client", False, {"origin": "macro"}, client=True)

    def session(version, suffix=""):
        folder = area / (version + suffix)
        folder.mkdir()
        recipe = json.loads((fixtures / "recipe.json").read_text())

        def expand(args):
            return [arg.replace("<private>", str(folder)).replace("<fixtures>", str(fixtures))
                    if not arg.endswith(".prg") else fixtures / arg for arg in args]

        label = version + suffix
        version_arg = recipe["version_flag"].replace("<variant>", version[-1])
        build(label + "-provider", *expand(recipe["provider"]), version_arg)
        build(label + "-link", *expand(recipe["session"]), f"-ldflag=-Wl,-Map,{folder / 'link.map'}")
        result, elapsed = run([*sandbox, "--chdir", folder, folder / "session"])
        costs[label + "-execute"] = {"process_ms": round(elapsed, 3), "bytes": len(result)}
        (folder / "session.json").write_bytes(result)
        return json.loads(result)

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    first = session("v1")
    second = session("v2")
    write(policy, {**manifest, "enabled": False})
    assert first == session("v1", "-legacy")
    records["legacy-off"] = {"status": "same-runtime-output-after-clean-build",
                             "profile": request["profile"]}
    assert first["field"] == 17 and second["field"] == 18, (first, second)
    for row in (first, second):
        assert row["missing_field"] is None and row["hrb_bytes"] > 0
        assert row["checked_valid"] == " 7" and row["checked_invalid"] is None
        assert row["assumed_valid"] == 7 and row["assumed_counterexample"] == "bad"
        assert row["closure_after_return"] == ["captured from PRIVATE", "outer"]
        assert (row["area_before"], row["area_after"], row["interface_return"]) == ("FIRST", "SECOND", 1)
        assert row["shared_after"] == 3
        assert row["macro"] == row["header"] == row["client_header"] == 13

    products = {}
    for version in ("v1", "v2"):
        folder = area / version
        products[version] = {name: digest(folder / name)
                             for name in ("libboundary.a", "session", "generated.hrb")}
        link_map = (folder / "link.map").read_text()
        resolution = [line.replace(str(area), "<private>").strip()
                      for line in link_map.splitlines()[:45]
                      if "libboundary.a(" in line or "HB_FUN_READBOUNDARY" in line]
        assert any("HB_FUN_READBOUNDARY" in line for line in resolution), link_map[:5000]
        assert resolution, link_map[:5000]
        products[version]["link_excerpt"] = resolution

    assert products["v1"]["libboundary.a"] != products["v2"]["libboundary.a"]
    review = copy.deepcopy(manifest)
    claim = manifest["records"]["D-field-1"]
    review["claims"] = {"D-field-1": {**claim, "artifact_sha256": products["v1"]["libboundary.a"]}}
    for version, expected in (("v1", "matches-reviewed-artifact"), ("v2", "revalidation-required")):
        row = ask(version + "-binding", True, {"claim": "D-field-1",
                  "product": f"{version}/libboundary.a"}, review)
        assert row["provider"] == expected
    review["claims"]["D-field-1"].pop("artifact_sha256")
    row = ask("unproven-provider", True, {"claim": "D-field-1"}, review)
    assert row["provider"] == "effective-provider-unproven"
    records["evidence"] = {
        "demonstrated_in_scope": "archive member named by the linker for HB_FUN_READBOUNDARY",
        "checked_at_runtime": ["checked_valid", "checked_invalid", "missing_field"],
        "assumed": ["D-field-1", "D-hrb-1", "D-number-1"],
        "unknown": {
            "reference": "missing official complete reference destination trace",
            "closure": "missing coverage of block invocations and escaping cells",
            "private": "missing complete dynamic binding trace",
            "work_area": "missing complete RDD decisions and external effects"
        }
    }
    records["sessions"] = {"v1": first, "v2": second, "products": products,
                           "compiler": digest(hbmk.parent / "harbour"),
                           "coordinator": digest(hbmk)}
    review["records"]["session-observation"] = {
        "status": "observed-and-contradicted", "file": "fixtures/session.prg",
        "session_sha256": digest(area / "v1/session.json"),
        "checked_valid": first["checked_valid"], "checked_invalid": first["checked_invalid"],
        "counterexample": first["assumed_counterexample"],
    }
    ask("consumer-observed-chain", False, {"unit": "fixtures/consumer.prg",
        "consumer": "consumer"}, review, client=True)

print(json.dumps({"controls": records, "costs": costs}, indent=2, ensure_ascii=False))
