"""Check producer suppression, transport adulteration and output parity."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

area, current, suppression, original = map(Path, sys.argv[1:])
unit = original / "project/fresh.prg"
project = area / "project"
project.mkdir()
shutil.copyfile(unit, project / unit.name)
shutil.copyfile(unit.with_name("choice.ch"), project / "choice.ch")
unit = project / unit.name
(project / "annotations.json").write_text('{"declared":"DELIBERATELY_WRONG"}')
target = next(row for row in json.loads((original / "oracle.json").read_text())
              if row["kind"] == "PARAMETER")
site = list(map(str, target["at"]))
release = (current / "lib/hbci/current").resolve()
sys.path.insert(0, str(release))
from build import sha
from live import invoke, recipe
from transport import Rejected, checksum, decode

manifest = json.loads((release / "build/build.json").read_text())
config = recipe(area, unit, [], [], 3, installation=release, cwd=project)
run = "a" * 32
summary = {}


def compile_case(label, variant, warnings, observe):
    binary = manifest["binaries"][variant]["path"]
    products = area / "products"
    eventfile = area / f"{label}.tsv"
    started = perf_counter()
    result, outputs, _, compile_ms = invoke(dict(config, warnings=warnings), binary, products,
                                run if observe else None, eventfile if observe else None)
    summary[label] = dict(wall_ms=round((perf_counter() - started) * 1000, 3),
                          compile_ms=round(compile_ms, 3), products={name: sha(body) for name, body in outputs.items()},
                          status=result.returncode)
    shutil.rmtree(products)
    return result.returncode, result.stdout, result.stderr, outputs


for warnings in (1, 3):
    official = compile_case(f"official-{warnings}", "reference", warnings, False)
    assert not official[0]
    assert official == compile_case(f"off-{warnings}", "observed", warnings, False)
    assert official == compile_case(f"on-{warnings}", "observed", warnings, True)

raw = (area / "on-3.tsv").read_bytes()
lines = raw.splitlines(keepends=True)
index = next(i for i, line in enumerate(lines) if line.startswith(b"declared-type\t"))
fields = lines[index].rstrip(b"\n").split(b"\t")
identity = int(fields[1])


def reseal(payload):
    content = b"".join(payload)
    return content + f"end\t{len(payload)}\t{checksum(content)}\t0\n".encode()


def reject(name, stream):
    try:
        decode(stream, run, config, 0)
    except Rejected as error:
        summary[name] = str(error)
    else:
        raise AssertionError(name)


changed = list(lines[:-1])
fields[1] = str(identity + 1).encode()
changed[index] = b"\t".join(fields) + b"\n"
reject("wrong_identity", reseal(changed))
reject("wrong_abi", reseal([lines[0].replace(b"\t11\t", b"\t10\t", 1), *lines[1:-1]]))
assert str(identity) not in {str(key) for key in decode(
    reseal(lines[:index] + lines[index + 1:-1]), run, config, 0)["evidence"]["declared_types"]}
summary["omitted_event"] = "unknown"

# Compare an invalid compile with both observers and a known parse failure.
original_bytes = unit.read_bytes()
try:
    unit.write_text("FUNCTION Invalid(\n")
    failed = compile_case("official-invalid", "reference", 3, False)
    assert failed[0] and failed[2]
    assert failed == compile_case("off-invalid", "observed", 3, False)
    assert failed == compile_case("on-invalid", "observed", 3, True)
finally:
    unit.write_bytes(original_bytes)

# Construct a disposable installation from the installed package and the control build.
prefix = area / "control-prefix"
shutil.copytree(current, prefix, symlinks=True)
control_release = (prefix / "lib/hbci/current").resolve()
control = json.loads((suppression / "build.json").read_text())
assert control["declared_type_suppressed"]
for variant in control["binaries"]:
    path = control_release / "build" / variant / "harbour"
    shutil.copyfile(control["binaries"][variant]["path"], path)
    control["binaries"][variant]["path"] = str(path)
shutil.copyfile(suppression / "authority.so", control_release / "build/authority.so")
(control_release / "build/build.json").write_text(json.dumps(control))
metadata = control_release / "release.json"
metadata.write_text(json.dumps(dict(json.loads(metadata.read_text()), release="control-suppressed")))
cli = [prefix / "bin/hbci", "--project", project, "--state-dir", area / "state", "--profile", "control"]
for args in (["init", "--file", unit.name, "--warnings", "3"], ["index"],
             ["declared-type", "--at", *site]):
    answer = json.loads(subprocess.check_output([*cli, *args], cwd=area))
assert answer["state"] == "current" and answer["resolution"] == "unknown", answer
row, = answer["rows"]
assert row["declaration"] == {"state": "unknown"}
assert not any(p.name in {"results", "annotations.json"} for p in control_release.rglob("*"))
summary["suppressed_native_event"] = "unknown in clean installed index"
print(json.dumps(summary))
