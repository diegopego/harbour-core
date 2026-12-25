"""Recompile em duas áreas vazias e confira os resultados versionados."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys

from collect12 import LAB, build, collect, old, previous
from bindings12 import attach
from evaluate12 import ALERT, DBEDIT, check_queries, fixtures, native_checks, regressions, rename
from hbcapture import seal


def runtime(folder):
    work = folder / "objects"
    work.mkdir()
    compiled = old.run([old.BIN.with_name("hbmk2"), "driver.prg", "escape.prg", "siblings.prg", "nested.prg",
                        "-quiet", "-trace", "-gtstd", "-workdir=" + str(work), "-ocontrol"], folder)
    provider = str(old.BIN).encode()
    assert sum(provider in line for line in compiled.stdout.splitlines()) == 1, "hbmk2 não mostrou o Harbour A"
    execution = old.run([folder / "control"], folder)
    assert execution.stdout == b"18,19;16,26;37,27;38,78;42" and not execution.stderr, execution.stdout
    return dict(status=execution.returncode, stdout=execution.stdout.decode(), stderr=old.channel(execution.stderr),
                build_status=compiled.returncode, compiler="bin/linux/gcc/harbour",
                compiler_path_verified_by_hbmk2_trace=True)


def project(case, read):
    def sites(row):
        origin = row["origin"]
        output = {key: value for key, value in origin.items() if key != "fragments"}
        output["sites"] = []
        for fragment in origin["fragments"]:
            if physical := fragment["origin"]:
                point = {key: value for key, value in physical.items() if key != "sha256"}
                raw = read(physical["path"], case["profile"])
                start = physical["range"][0]
                point["column"] = start - raw.rfind(b"\n", 0, start)
                output["sites"].append({**point, "root": fragment["root"], "pp_range": fragment["pp_range"],
                                        "chain": fragment["chain"]})
            else:
                output.setdefault("gaps", []).append(fragment)
        return {**row, "origin": output}

    keep = ("unit", "profile", "options", "valid", "parity", "B_equals_C", "files", "revision", "runs",
            "flow_hashes", "return_count", "join_count", "multiplicity", "native_stream", "native_counts", "brace_deliveries")
    data = {key: case[key] for key in keep}
    # Preserve positions, IDs and native evidence. Function registration internals
    # are already present in the inherited observation, hashed above.
    data["functions"] = [{"id": row["id"], "name": row["registered_name"]} for row in case["functions"]
                         if row["accepted"]]
    data["declarations"] = [sites(row) for row in case["declarations"]]
    data["uses"] = [sites(row) for row in case["uses"]]
    data["native"] = {**case["native"]}
    for kind in ("block", "parameter"):
        data["native"][kind] = [sites(row) for row in case["native"][kind]]
    data["integrity"] = seal(data)
    return data


def run_round(folder, root):
    info, b, c, cbstart = build(folder)
    fixtures_in = folder / "inputs"
    renamed = folder / "renamed"
    fixtures_in.mkdir()
    renamed.mkdir()
    for path in (LAB / "fixtures").glob("*.prg"):
        shutil.copyfile(path, fixtures_in / path.name)
        if path.name in ("siblings.prg", "escape.prg", "nested.prg", "driver.prg"):
            (renamed / path.name).write_bytes(rename(path.read_bytes()) if path.name == "siblings.prg"
                                              else path.read_bytes())
    shutil.copyfile(previous.UP09 / "fixtures/slots.prg", fixtures_in / "slots.prg")

    def read(path, profile):
        if profile == "renomeado":
            return (renamed / path).read_bytes()
        if (fixtures_in / path).is_file():
            return (fixtures_in / path).read_bytes()
        return (root / path).read_bytes()

    cases = []
    for cwd, unit, profile, options in (
        *((fixtures_in, name + ".prg", "original", ()) for name in
          ("escape", "siblings", "nested", "outer-param", "early", "slots")),
        (renamed, "siblings.prg", "renomeado", ()),
        (root, DBEDIT, "original", ("-iinclude",)),
        (root, ALERT, "original", ("-iinclude",)),
        (root, ALERT, "sem-undoc", ("-iinclude", "-undef:HB_CLP_UNDOC")),
        (root, old.REAL, "original", ("-iinclude",)),
    ):
        cases.append(collect(b, c, cbstart, cwd, unit, profile, options))
    original_escape = deepcopy(cases[0])
    for case in cases:
        attach(case)
    index = {(case["unit"], case["profile"]): case for case in cases}
    evaluation = {"oracle": fixtures(cases, read, original_escape), "native": native_checks(index, read),
                  "regressions": regressions(index, read, old.REAL),
                  "execution": {"original": runtime(fixtures_in), "renomeado": runtime(renamed)}}
    published = {DBEDIT, ALERT, "escape.prg", "siblings.prg", "nested.prg", "outer-param.prg", "early.prg"}
    result = {"schema": 1, "core": old.UPSTREAM, "build": info,
              "cases": [project(case, read) for case in cases if case["unit"] in published],
              "controls": [{key: case[key] for key in ("unit", "profile", "valid", "parity", "B_equals_C",
                                                        "runs", "flow_hashes", "multiplicity")}
                           for case in cases if case["unit"] not in published],
              "evaluation": evaluation}
    evaluation["queries"] = check_queries(result)
    return result


def snapshot():
    return old.prior.prior.snapshot()

def main():
    root, area = map(Path, sys.argv[1:3])
    args = sys.argv[3:]
    assert args in ([], ["--record"])
    assert not old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    assert (root / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    before = snapshot()
    try:
        rounds = []
        for name in ("one", "two"):
            folder = area / name
            folder.mkdir()
            result = run_round(folder, root)
            rounds.append(old.encode(result))
            print(f"Rodada {name} validada.", flush=True)
    finally:
        assert snapshot() == before, "alteração no checkout, índice ou ignorados"
    first, second = rounds
    assert first == second, "as rodadas diferem"
    repeat = {"rounds": 2, "identical": True, "sha256": old.sha256(first),
              "ignored_files_checked": len(before[1])}
    for name, data in (("observations.json", first), ("repeat.json", old.encode(repeat))):
        path = LAB / "results" / name
        if args == ["--record"]:
            path.write_bytes(data)
        elif name == "repeat.json":
            expected = json.loads(path.read_bytes())
            assert all(expected[key] == repeat[key] for key in ("rounds", "identical", "sha256")), name
        else:
            assert path.read_bytes() == data, name
    print(json.dumps(repeat, ensure_ascii=False))


if __name__ == "__main__":
    main()
