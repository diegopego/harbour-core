"""Record official tool outputs for reviewed fixtures."""
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter_ns

lab, area, root = map(Path, sys.argv[1:])
harbour = root / "bin/linux/gcc/harbour"
hbmk = harbour.with_name("hbmk2")
env = {"PATH": "/usr/bin:/bin", "HOME": str(area), "TMPDIR": str(area), "LC_ALL": "C"}
cases = {}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(*argv):
    start = perf_counter_ns()
    p = subprocess.run(argv, cwd=area, env=env, capture_output=True, timeout=120)
    return dict(argv=list(map(str, argv)), status=p.returncode, stdout=p.stdout.decode(errors="replace"),
                stderr=p.stderr.decode(errors="replace"), ms=(perf_counter_ns() - start) / 1e6)


def record(name, stage, kind, flags, limit, **output):
    cases[name] = {"stage": stage, "class": kind, "profile": flags, "limit": limit, **output}
    return cases[name]


def compile_prg(name, source, *flags, stage=86):
    output = area / (name + ".c")
    pp_dir = area / name
    pp_dir.mkdir()
    trace = ["-p+"] if stage >= 89 else []
    result = run(harbour, source, "-n", "-q0", f"-p{pp_dir}/", *trace, "-gc0",
                 f"-i{root / 'include'}", f"-o{output}", *flags)
    artifacts = {}
    for path in (output, *sorted(pp_dir.iterdir())):
        if path.exists():
            artifacts[path.suffix] = dict(sha256=digest(path), bytes=path.stat().st_size)
            if path.suffix in (".ppo", ".ppt") and stage >= 89:
                artifacts[path.suffix]["text"] = path.read_text(errors="replace")
    return record(name, stage, "compiler-output", flags,
                  "Aceitação e diagnósticos desta receita. Sem prova de valores.",
                  unit=source, bytes=Path(source).stat().st_size, sha256=digest(source),
                  output=result, artifacts=artifacts)


def build(name, sources, flags, stage, target="program", link_map=False):
    options = ["-gtcgi", "-q", "-trace", "-rebuild", f"-o{target.removeprefix('lib').removesuffix('.a') if '-hblib' in flags else target}"]
    if link_map:
        options.append("-ldflag=-Wl,-Map=product.map,--cref")
    result = run(hbmk, *options, *flags, *sources)
    row = record(name, stage, "build-product", flags,
                 "Receita com alcance local ao produto.", output=result,
                 units={s: digest(s) for s in sources})
    if result["status"] == 0:
        row["product_sha256"] = digest(target)
        if link_map:
            row["link_map"] = dict(sha256=digest("product.map"), excerpt=[
                line for line in Path("product.map").read_text().splitlines()
                if any(symbol in line for symbol in ("HB_FUN_BOUNDARYVALUE", "HB_FUN_MYFUNC"))][:20])
    return row


sandbox = ["bwrap", "--unshare-all", "--die-with-parent", "--clearenv",
           "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib",
           "--ro-bind-try", "/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc",
           "--ro-bind", area, area, "--chdir", area, "--setenv", "PATH", "/usr/bin",
           "--setenv", "HOME", area, "--setenv", "LC_ALL", "C"]


def execute(row, target="program", *args):
    assert row["output"]["status"] == 0, row["output"]
    result = run(*sandbox, area / target, *args)
    assert "bwrap:" not in result["stderr"], result
    row["execution"] = {"class": "observed-execution", "product_sha256": digest(target), **result}
    return result


for level in ("-w0", "-w1", "-w3"):
    for stem in ("legacy", "catalog", "inline-return", "intrinsic"):
        compile_prg(f"{stem}-{level[1:]}", f"fixtures/{stem}.prg", level,
                    "-es0", stage=88 if stem == "intrinsic" else 86)
    compile_prg(f"core-class-{level[1:]}", str(root / "src/rtl/tgetlist.prg"), level, "-es0")
compile_prg("catalog-w3-es2", "fixtures/catalog.prg", "-w3", "-es2")
for level in ("-w1", "-w3"):
    archive = area / "libreal.a"
    (area / "real-work").mkdir(exist_ok=True)
    real = run(hbmk, str(root / "contrib/hbtest/hbtest.hbp"), "-trace", "-rebuild", "-inc-",
               f"-workdir={area / 'real-work'}", f"-o{area / 'real'}", level)
    record(f"real-hbtest-{level[1:]}", 86, "real-project-build", [level],
           "Projeto compilado sem execução. Trace registra flags efetivas.",
           output=real, product_sha256=digest(archive) if archive.exists() else None)
    archive.unlink(missing_ok=True)
    execute(build(f"legacy-run-{level[1:]}", ["fixtures/legacy.prg"], [level], 86))
    member = execute(build(f"member-{level[1:]}", ["fixtures/member.prg"], [level], 87))
    assert member["stdout"].split() == ["accepted", "7", "refused", "44", "7"], member
    assert real["status"] == 0 and cases[f"real-hbtest-{level[1:]}"]["product_sha256"], real
    execute(build(f"arguments-{level[1:]}", ["fixtures/arguments.prg"], [level], 88))

for variant in ("1", "2"):
    build(f"archive-{variant}", [f"fixtures/provider{variant}.prg"], ["-hblib"], 89,
          target="libboundary.a")
    row = build(f"boundary-{variant}", ["fixtures/boundary.prg"],
                ["-w3", "-L.", "-lboundary"], 89, link_map=True)
    execute(row)
    Path("libboundary.a").rename(f"reviewed-provider-{variant}.a")

compile_prg("boundary-ppo", "fixtures/boundary.prg", "-w3", stage=89)
for layout in ("single", "split"):
    sources = ["fixtures/main.prg", "fixtures/middle.prg", "fixtures/leaf.prg"]
    if layout == "single":
        Path("fixtures/single.prg").write_bytes(b"\n".join(Path(s).read_bytes() for s in sources))
        sources = ["fixtures/single.prg"]
    for profile, flags in (("legacy", ["-w1"]), ("declared-w1", ["-w1", "-dDECLARED"]),
                           ("declared-w3", ["-w3", "-dDECLARED"])):
        for variant, delta in (("valid", []), ("mutant", ["-dMUTANT"])):
            row = build(f"{layout}-{profile}-{variant}", sources, [*flags, *delta], 90)
            execute(row)
            if layout == "split" and profile == "declared-w3":
                for source in sources:
                    stem = Path(source).stem
                    compile_prg(f"expanded-{stem}-{variant}", source, *flags, *delta, stage=90)
        if profile == "legacy":
            repeat = build(f"{layout}-legacy-parity", sources, flags, 90)
            execute(repeat)
            first = cases[f"{layout}-legacy-valid"]
            repeat["comparison"] = dict(
                same_product=first["product_sha256"] == repeat["product_sha256"],
                same_output=first["execution"]["stdout"] == repeat["execution"]["stdout"])


for variant, delta in (("valid", []), ("mutant", ["-dMUTANT"])):
    library = build(f"mixed-provider-{variant}", ["fixtures/middle.prg", "fixtures/leaf.prg"],
                    ["-hblib", "-w1", *delta], 90, target="libchain.a")
    row = build(f"mixed-consumer-{variant}", ["fixtures/main.prg"],
                ["-w3", "-dDECLARED", "-L.", "-lchain"], 90, link_map=True)
    row["provider_case"] = f"mixed-provider-{variant}"
    execute(row)
    assert library["output"]["status"] == 0, library
    Path("libchain.a").unlink()

# Edit a transitive header, observe a failing build, and restore before re-querying.
header = Path("fixtures/interface.ch")
prior = header.read_bytes()
start = perf_counter_ns()
try:
    header.write_bytes(prior + b"\nDECLARE (\n")
    broken = compile_prg("broken-header", "fixtures/main.prg", "-w3", "-dDECLARED", stage=90)
    assert broken["output"]["status"] != 0 and ".c" not in broken["artifacts"], broken
    broken["previous_valid"] = {"case": "expanded-main-valid", "status": "historical"}
    broken["edit_to_diagnostic_ms"] = (perf_counter_ns() - start) / 1e6
    broken["edited_header_sha256"] = digest(header)
finally:
    header.write_bytes(prior)
restored = compile_prg("restored-header", "fixtures/main.prg", "-w3", "-dDECLARED", stage=90)
assert restored["output"]["status"] == 0

from supplements import annotations, trust

annotations(lab, cases, record, digest, compile_prg)
trust(lab, cases, record, run, digest)

matrix = dict(
    snapshot=dict(core="4b1fbdf964b8520ccd3a03d710512e50df682f53",
                  base="eae30392e3ea338762c4cc3db63134e01978ccf5",
                  fixtures={str(p): dict(sha256=digest(p), bytes=p.stat().st_size)
                            for p in sorted(Path("fixtures").iterdir())}),
    producer=dict(harbour_sha256=digest(harbour), hbmk2_sha256=digest(hbmk),
                  version=run(harbour, "-build"), gcc=run("gcc", "--version"), ld=run("ld", "--version")),
    peak_children_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, cases=cases)
for level in ("w0", "w1", "w3"):
    assert cases[f"legacy-{level}"]["output"]["status"] == 0
    assert cases[f"catalog-{level}"]["output"]["status"] == 0
    assert "E0030" in cases[f"inline-return-{level}"]["output"]["stderr"]
    assert "E0021" in cases[f"intrinsic-{level}"]["output"]["stderr"]
assert "W0019" in cases["catalog-w3"]["output"]["stderr"]
assert "W0019" not in cases["catalog-w1"]["output"]["stderr"]
assert cases["catalog-w3-es2"]["output"]["status"] != 0
for level in ("w1", "w3"):
    out = cases[f"arguments-{level}"]["execution"]["stdout"]
    assert [line.split() for line in out.strip().splitlines()][:8] == [
        ["assignment", "text"], ["absent", "0"], ["explicit", "1"], ["hole", "2"],
        ["explicit-pair", "2"], ["excess", "2"], ["reference", "6", "6"], ["expression", "6"]]
for name, row in cases.items():
    if row["stage"] != 90 or "execution" not in row:
        continue
    observed = row["execution"]
    if name.endswith("mutant"):
        assert observed["status"] == 1 and "BASE/1081" in observed["stderr"], row
        assert "a bad" in observed["stdout"] and "MAIN(12)" in observed["stderr"], row
        row["first_observed_failure"] = dict(file="fixtures/single.prg" if name.startswith("single")
                                             else "fixtures/main.prg", line=12,
                                             producer="Harbour VM", diagnostic="BASE/1081",
                                             previous_gap="sem verificação oficial demonstrada no retorno ou atribuição")
    else:
        assert observed["status"] == 0 and observed["stdout"].split() == ["b", "1", "a", "2", "sum", "22"], row
    if "comparison" in row:
        assert all(row["comparison"].values()), row

Path("matrix.json").write_text(json.dumps(matrix, ensure_ascii=False, indent=2))
client = build("client-build", [str(lab.parent / "81-85-trust" / "client.prg")], ["-w3"], 90,
               target="client")
args = (area / "bin/hbci-types-evidence", area, "matrix.json", "split-declared-w3-mutant")
repetitions = [run(*args) for _ in range(4)]
answer = execute(client, "client", *args)
assert all(r["status"] == 0 and r["stdout"] == answer["stdout"] for r in repetitions)
client["execution"].pop("stdout")
matrix["interfaces"] = dict(case=args[-1], cli_ms=[r["ms"] for r in repetitions],
                            harbour_client_ms=answer["ms"], bytes=len(answer["stdout"].encode()),
                            independent_codex="pending")
matrix["temporary_bytes"] = sum(p.stat().st_size for p in Path(".").rglob("*") if p.is_file())
print(json.dumps(matrix, ensure_ascii=False, indent=2))
