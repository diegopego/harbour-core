"""Reproduce the variants twice inside the private area made by reproduce.sh."""
import json
from pathlib import Path
import shutil
import sys

from collect11 import LAB, UP09, build, collect, old, prior
from bindings import integrity
from evaluate09 import evaluate
from evaluate11 import assess, rename, runtime

ROOT, AREA = map(Path, sys.argv[1:3])


def run_round(folder):
    info, variant = build(folder)
    baseline, cases = [], []
    inherited = list(prior.inputs(folder))
    for args in inherited:
        b, c = collect(folder, variant, *args)
        b["integrity"] = integrity(b)
        baseline.append(b)
        cases.append(c)
    fixture = folder / "up11-input"
    renamed = folder / "up11-renamed"
    fixture.mkdir()
    renamed.mkdir()
    for path in (LAB / "fixtures").glob("*.prg"):
        shutil.copyfile(path, fixture / path.name)
    (renamed / "statics.prg").write_bytes(rename((fixture / "statics.prg").read_bytes()))
    shutil.copyfile(fixture / "driver.prg", renamed / "driver.prg")
    for args in ((ROOT, "src/rtl/alert.prg", "sem-undoc", ("-iinclude", "-undef:HB_CLP_UNDOC")),
                 (fixture, "statics.prg", "original"),
                 (renamed, "statics.prg", "renomeado"),
                 (fixture, "oper.prg", "original")):
        b, c = collect(folder, variant, *args)
        baseline.append(b)
        cases.append(c)
    regression = evaluate(baseline[:len(inherited)], folder, old)
    for case in cases:
        case["integrity"] = integrity(case)
    evaluation = assess(cases, baseline, regression)
    evaluation["runtime"] = runtime(old, fixture, renamed)
    selected = {"statics.prg", "src/rtl/alert.prg", "oper.prg", "invalid.prg"}
    controls = [{key: case[key] for key in ("unit", "profile", "valid", "parity", "B_equals_C", "runs",
                                           "observer_events", "flow_hashes")}
                for case in cases if case["unit"] not in selected]
    return {"schema": 1, "build": info, "cases": [case for case in cases if case["unit"] in selected],
            "controls": controls, "evaluation": evaluation}


def main():
    args = sys.argv[3:]
    assert args in ([], ["--record"])
    assert not old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    assert (LAB / "SPEC.md").read_bytes() == (ROOT / "SPIKE-MAIN.md").read_bytes()
    before = old.prior.prior.snapshot()
    try:
        runs = []
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            runs.append(old.encode(run_round(folder)))
    finally:
        assert old.prior.prior.snapshot() == before, "alteração no checkout, índice ou ignorados"
    first, second = runs
    assert first == second, "as rodadas diferem"
    repeat = {"rounds": 2, "identical": True, "sha256": old.sha256(first),
              "ignored_files_checked": len(before[1])}
    for name, data in (("observations.json", first), ("repeat.json", old.encode(repeat))):
        path = LAB / "results" / name
        if args == ["--record"]:
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data, name
    print(json.dumps(repeat, ensure_ascii=False))


if __name__ == "__main__":
    main()
