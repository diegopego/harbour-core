"""Reproduce the trust controls using only the supplied synthetic fixtures."""
import copy
import hashlib
import json
import os
from pathlib import Path
import resource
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
        actual, client_elapsed = run([*sandbox, area / "client", *args])
        assert actual == raw, (actual, raw)
    records[label] = row
    costs[label] = {"process_ms": round(elapsed, 3), "bytes": len(raw)}
    if client:
        costs[label]["client_sandbox_ms"] = round(client_elapsed, 3)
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
profile = ask("profile", False, {"profile": "other", "changed": "profile-direct-v1"})
assert profile["impact"]["direct"] == ["grant-81"]
assert "consumer" in profile["impact"]["documented"]
ask("recipe", False, {"recipe": "other"})
ask("duplicate", False, config={**manifest, "grants": manifest["grants"] * 2})
missing_actor = copy.deepcopy(manifest)
missing_actor["grants"][0]["actor"] = ["invalid"]
assert ask("missing-actor", False, config=missing_actor)["reason"] == "missing-declaration"
ask("off", False, config={**manifest, "enabled": False})
missing_interface = ask("missing-interface", True, {"claim": "absent"})
assert missing_interface["boundary_review"] == "refused"
inventory = ask("inventory", True, {"inventory": True})
assert len(inventory["inventory"]["grants"]) == 1

header = fixtures / "shared.ch"
before = header.read_bytes()
edited_at = perf_counter_ns()
header.write_bytes(before + b"\n")
edited = ask("header-edit", False, {"changed": "shared-header"})
costs["header-edit"]["edit_through_reply_ms"] = round((perf_counter_ns() - edited_at) / 1e6, 3)
assert "consumer" in edited["impact"]["documented"]
assert edited["impact"]["candidates"]
assert edited["impact"]["unknown"]
header.write_bytes(before)
revoked = ask("revoked", False, {"changed": "grant-81"}, {**manifest, "grants": []})
assert revoked["impact"]["direct"] == ["D-field-1", "D-hrb-1"]
assert revoked["impact"]["documented"] == ["D-field-1", "D-hrb-1", "consumer"]
for i in range(3):
    assert ask(f"restored-{i + 1}", True)["reason"] == records["accepted"]["reason"]

# Exercise a cycle and a deep declared chain without recursion or inferred edges.
graph_config = copy.deepcopy(manifest)
graph = graph_config["records"]
for i in range(128):
    graph[f"control-{i}"] = {"status": "declared", "depends_on": [f"control-{(i + 1) % 128}"]}
control = ask("cycle-depth", False, {"unit": "fixtures/consumer.prg", "consumer": "control-0"}, graph_config)
assert [row["id"] for row in control.pop("chain")] == [f"control-{i}" for i in range(128)]
control["verified_distinct_nodes"] = 128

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
                  "product": f"{version}/libboundary.a", "changed": "provider-product"}, review)
        assert row["provider"] == expected
    review["claims"]["D-field-1"].pop("artifact_sha256")
    row = ask("unproven-provider", True, {"claim": "D-field-1"}, review)
    assert row["provider"] == "effective-provider-unproven" and row["boundary_review"] == "refused"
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

footprint = {
    "children_peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    "scratch_regular_file_bytes": sum(path.stat().st_size for path in area.rglob("*")
                                      if not path.is_symlink() and path.is_file()),
}
print(json.dumps({"controls": records, "costs": costs, "footprint": footprint},
                 indent=2, ensure_ascii=False))
