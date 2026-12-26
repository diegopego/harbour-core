"""Reproduza a comparação com o Harbour oficial em duas rodadas."""
import gzip
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

ROOT, AREA = map(Path, sys.argv[1:3])

from collect14 import LAB, build, collect, old
from hbmsg import seal
from relations import project

DBEDIT = "src/rtl/dbedit.prg"
KEEP = ("unit", "profile", "options", "valid", "parity", "B_equals_C", "files", "revision", "runs",
        "flow_hashes", "native_stream", "calls_stream", "message_stream", "pp_sites_stream", "return_count")


def snapshot():
    spec = importlib.util.spec_from_file_location("snapshot10", LAB.parent / "10-codex-queries/snapshot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cwd = Path.cwd()
    try:
        os.chdir(ROOT)
        return mod.snapshot()
    finally:
        os.chdir(cwd)


def runtime(directory, unit):
    work = directory / Path(unit).stem
    work.mkdir()
    built = old.run([old.BIN.with_name("hbmk2"), unit, "-quiet", "-trace", "-gtstd",
                     f"-i{ROOT / 'include'}", f"-workdir={work}", f"-o{work / 'control'}"], directory)
    assert any(str(old.BIN).encode() in line for line in built.stdout.splitlines())
    run = old.run([work / "control"], directory)
    return dict(stdout=run.stdout.decode("ascii"), stderr=old.channel(run.stderr), status=run.returncode,
                build_status=built.returncode, verified_A_path=True)


def run_round(folder):
    from evaluate14 import evaluate, dbedit_control
    info, b, c, cbstart = build(folder)
    fixtures, edited = (folder / name for name in ("fixtures", "edited"))
    fixtures.mkdir()
    edited.mkdir()
    for source in sorted((LAB / "fixtures").glob("*.prg")):
        shutil.copyfile(source, fixtures / source.name)
    raw = (fixtures / "dispatch.prg").read_bytes()
    assert raw.count(b'RETURN "L"') == 1
    (edited / "dispatch.prg").write_bytes(raw.replace(b'RETURN "L"', b'RETURN "X"'))
    include = (f"-i{ROOT / 'include'}",)
    jobs = [(fixtures, name + ".prg", "original", include)
            for name in ("minimal", "dispatch", "kinds", "invalid")]
    jobs += [(edited, "dispatch.prg", "editado", include), (ROOT, old.REAL, "original", ("-iinclude",)),
             (ROOT, old.REAL, "sem-c53", ("-iinclude", "-undef:HB_COMPAT_C53")),
             (ROOT, DBEDIT, "original", ("-iinclude",))]
    cases, inputs = [], {}
    for cwd, unit, profile, flags in jobs:
        native_case, msg, calls, pos = collect(b, c, cbstart, cwd, unit, profile, flags)
        result = {key: native_case[key] for key in KEEP}
        result["options"] = [arg.replace(str(ROOT), "<checkout>") for arg in result["options"]]
        result.update(project(native_case, msg, calls, pos))
        if unit == DBEDIT:
            result["dbedit_control"] = dbedit_control(native_case, result, (cwd / unit).read_bytes())
        result["integrity"] = seal(result)
        cases.append(result)
        inputs[unit, profile] = (native_case, msg, calls, pos)
        print(unit, profile, result["counts"], flush=True)
    execution = {name: runtime(cwd, unit) for name, cwd, unit in (
        ("minimal", fixtures, "minimal.prg"), ("dispatch", fixtures, "dispatch.prg"),
        ("dispatch_editado", edited, "dispatch.prg"), ("kinds", fixtures, "kinds.prg"))}
    data = dict(schema=1, core=old.UPSTREAM, build=info, cases=cases, execution=execution)
    data["evaluation"] = evaluate(data, inputs)
    return data


def main():
    assert sys.argv[3:] in ([], ["--record"])
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    assert not old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    before = snapshot()
    try:
        rounds = []
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            rounds.append(old.encode(run_round(folder)))
            print(f"Rodada {name} concluída.", flush=True)
    finally:
        assert snapshot() == before, "alteração durante a medição no checkout, índice ou ignorados"
    first, second = rounds
    assert first == second, "rodadas divergentes"
    repeat = dict(rounds=2, identical=True, sha256=old.sha256(first), ignored_files_checked=before["ignored_count"])
    data = json.loads(first)
    summary = dict(core=data["core"], cases=[{key: case[key] for key in
                   ("unit", "profile", "revision", "valid", "counts", "parity", "B_equals_C")}
                   for case in data["cases"]], evaluation=data["evaluation"], execution=data["execution"])
    summary_bytes = (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode()
    outputs = {"observations.json.gz": gzip.compress(first, mtime=0),
               "summary.json": summary_bytes, "repeat.json": old.encode(repeat)}
    for name, payload in outputs.items():
        path = LAB / "results" / name
        if sys.argv[3:]:
            path.write_bytes(payload)
        elif name == "repeat.json":
            expected = json.loads(path.read_bytes())
            assert all(expected[key] == repeat[key] for key in ("identical", "rounds", "sha256"))
        else:
            assert path.read_bytes() == payload
    print(json.dumps(repeat, ensure_ascii=False))


if __name__ == "__main__":
    main()
