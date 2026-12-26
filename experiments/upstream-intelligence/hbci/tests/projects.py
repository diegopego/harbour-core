"""Check public commands against real recipes and disposable projects."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
AREA = Path(sys.argv[1]).resolve()
PREFIX = AREA / "prefix"
HBCI = PREFIX / "bin/hbci"
STATE = AREA / "state"
BIN = CORE / "bin/linux/gcc/hbmk2"
OUTPUT = []


def run(argv, code=0, nice=True):
    started = perf_counter()
    result = subprocess.run(list(map(str, argv)), cwd=AREA, capture_output=True, timeout=240)
    payload = result.stdout if code == 0 else result.stderr
    assert result.returncode == code, (argv, result.returncode, result.stdout, result.stderr)
    data = json.loads(payload)
    if nice:
        OUTPUT.append(dict(command=list(map(str, argv)), bytes=len(payload),
                           ms=round((perf_counter() - started) * 1000, 3)))
    return data


def cli(*args, root=CORE, profile=None, code=0):
    profile_args = ["--profile", profile] if profile else []
    return run([HBCI, "--project", root, "--state-dir", STATE, *profile_args, *args], code)


def package(name):
    return ["--package", CORE / f"contrib/{name}/{name}.hbc"]


def open_hbp(path, profile, *args, root=CORE):
    cli("init", "--hbp", path, *args, "--hbmk2", BIN, root=root, profile=profile)
    return cli("index", "--details", root=root, profile=profile)


def capture22():
    real = {}
    for lib, packages, expected in (("hbnf", [], 99),
                                    ("hbtip", package("hbunix") + package("hbssl"), 17)):
        index = open_hbp(f"contrib/{lib}/{lib}.hbp", lib, *packages)
        assert index["summary"]["accepted"] == expected, index
        refusals = [(Path(r["unit"]).name, r["diagnostic"]) for r in index["units"]
                    if r["result"] == "recusada"]
        assert refusals == ([("encqp.prg", "modalidade de emissão incompatível")] if lib == "hbtip" else [])
        plan, = cli("builds", "--details", profile=lib)["rows"]
        plan = plan["payload"]
        unit = "contrib/hbnf/gcd.prg" if lib == "hbnf" else "contrib/hbtip/client.prg"
        replay, = cli("explain", "--unit", unit, "--details", profile=lib)["rows"]
        invocation = replay["provenance"]["compiler_invocation"]
        assert plan["origin"] == "hbmk2_planned" and invocation["origin"] == "replay_validated"
        assert replay["recipe"]["captured_options"] == plan["compiler_options"]
        assert invocation["argv"][2:2 + len(plan["compiler_options"])] == plan["compiler_options"]
        real[lib] = dict(counts=index["summary"], plan=plan["compiler_options"], unit=unit,
                         ledger=list(plan["files"]), invocation=invocation,
                         excluded=plan["excluded_inputs"], refusals=refusals)
    root = AREA / "fixture"
    root.mkdir()
    (root / "app.hbp").write_text("mode.hbc\nmain.prg\n")
    (root / "mode.hbc").write_text("prgflags=-DCHOICE=1\n")
    (root / "main.prg").write_text(
        "#if CHOICE == 1\nPROCEDURE FirstChoice()\n#else\nPROCEDURE SecondChoice()\n#endif\n   RETURN\n")
    first = open_hbp("app.hbp", "app", root=root)
    assert first["summary"]["accepted"] == 1, first
    assert cli("functions", "--name", "FirstChoice", root=root, profile="app")["observed"] == 1
    (root / "mode.hbc").write_text("prgflags=-DCHOICE=2\n")
    stale = cli("functions", "--name", "FirstChoice", root=root, profile="app")
    assert stale["state"] == "stale" and not stale["rows"], stale
    changed = cli("update", root=root, profile="app")
    assert changed["summary"]["collected"] == 1, changed
    assert cli("functions", "--name", "SecondChoice", root=root, profile="app")["observed"] == 1
    assert cli("functions", "--name", "FirstChoice", "--snapshot", first["snapshot"],
               root=root, profile="app")["observed"] == 1
    (root / "action.hbp").write_text("main.prg\n-plugin=unknown.hb\n")
    passive = cli("inventory", root=root)
    assert "action.hbp" in {d["path"] for d in passive["descriptors"]}
    refused = open_hbp("action.hbp", "action", root=root)
    assert refused["summary"]["selected"] == 0 and "sintaxe" in refused["refusal"], refused
    assert cli("status", root=root, profile="action")["coverage"] == "partial"
    return dict(real=real, stale=stale["state"], changed=changed["summary"], refused=refused["refusal"])


def main():
    run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
         "--compiler-source", CORE], nice=False)
    requested = {"22": capture22}
    result = requested[sys.argv[2]]()
    db_size = sum(p.stat().st_size for p in STATE.glob("*/index.sqlite"))
    text = json.dumps(dict(result=result, commands=OUTPUT, database_bytes=db_size), ensure_ascii=False, indent=2)
    print(text.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
