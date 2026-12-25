"""Reproduza a matriz A/B/C em duas áreas independentes."""
from pathlib import Path
import json
import shutil
import sys

from collect13 import LAB, UP12, build, collect, old
from bindings12 import attach
from evidence import evidence, totals

ROOT, AREA = map(Path, sys.argv[1:3])
DBEDIT = "src/rtl/dbedit.prg"


def inputs(folder):
    original = folder / "inputs"
    original.mkdir()
    for path in (LAB / "fixtures").glob("*.prg"):
        shutil.copyfile(path, original / path.name)
    for name in ("nested.prg", "outer-param.prg"):
        shutil.copyfile(UP12 / "fixtures" / name, original / name)
    changed = folder / "edited"
    changed.mkdir()
    raw = (original / "direct.prg").read_bytes()
    lines = raw.splitlines(keepends=True)
    assert lines[4][18:24] == b"Target"
    lines[4] = lines[4][:18] + b"Other_" + lines[4][24:]
    (changed / "direct.prg").write_bytes(b"".join(lines))
    return original, changed


def run_round(folder):
    info, baseline, changed, cbstart = build(folder)
    original, edited = inputs(folder)
    jobs = [(original, unit, "original", ()) for unit in
            ("direct.prg", "other.prg", "optimized.prg", "invalid.prg", "nested.prg", "outer-param.prg")]
    jobs += [(original, "optimized.prg", "extopt", ("-ko",)),
             (original, "partial.prg", "raiz-opcao", ("-dFRAGMENT=get",)), (edited, "direct.prg", "editado", ()), (ROOT, DBEDIT, "original", ("-iinclude",)),
             (ROOT, old.REAL, "original", ("-iinclude",))]
    cases = []
    inputs_by_key = {}
    for cwd, unit, profile, options in jobs:
        case, events, position = collect(baseline, changed, cbstart, cwd, unit, profile, options)
        attach(case)
        uses = evidence(case, events, position)
        cases.append((case, events, position, uses))
        inputs_by_key[unit, profile] = cwd
        print(unit, profile, totals(events, uses), flush=True)
    from evaluate13 import evaluate
    return evaluate(info, cases, inputs_by_key, original, edited)


def snapshot():
    import importlib.util
    spec = importlib.util.spec_from_file_location("up10_snapshot", LAB.parent / "10-codex-queries/snapshot.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Snapshot must enumerate from the original checkout.
    import os
    cwd = Path.cwd()
    os.chdir(ROOT)
    try:
        return module.snapshot()
    finally:
        os.chdir(cwd)


def main():
    args = sys.argv[3:]
    assert args in ([], ["--record"])
    assert not old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    before = snapshot()
    try:
        rounds = []
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            rounds.append(old.encode(run_round(folder)))
            print(f"Rodada {name} concluída.", flush=True)
    finally:
        assert snapshot() == before, "alteração no checkout, índice ou ignorados"
    first, second = rounds
    assert first == second, "as rodadas diferem"
    repeat = {"rounds": 2, "identical": True, "sha256": old.sha256(first),
              "ignored_files_checked": before["ignored_count"]}
    for name, data in (("observations.json", first), ("repeat.json", old.encode(repeat))):
        path = LAB / "results" / name
        if args:
            path.write_bytes(data)
        else:
            expected = json.loads(path.read_bytes())
            if name == "repeat.json":
                assert all(expected[key] == repeat[key] for key in ("rounds", "identical", "sha256")), name
            else:
                assert path.read_bytes() == data, name
    print(json.dumps(repeat, ensure_ascii=False))


if __name__ == "__main__":
    main()
