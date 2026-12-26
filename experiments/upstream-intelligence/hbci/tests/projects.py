"""Check public commands against real recipes and disposable projects."""
import json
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


def libraries23():
    reserved = "contrib/hbblink/hbblink.hbp"
    batch = cli("index-projects", "--family", "contrib", "--except", reserved)
    assert batch["projects"] == len(batch["rows"]) >= 70, batch
    assert next(row for row in batch["rows"] if row["path"] == reserved)["state"] == "excluded"
    assert any(row["state"] == "accepted" for row in batch["rows"])
    choices = {}
    for lib, name, line, packages in (
        ("hbnf", "ft_GCD", 22, []),
        ("hbmisc", "NumToTxtEN", 6, []),
        ("hbhttpd", "UHttpdNew", 65, package("hbssl")),
    ):
        index = open_hbp(f"contrib/{lib}/{lib}.hbp", lib, *packages)
        found = cli("functions", "--name", name, profile=lib)
        assert found["observed"] == 1 and found["rows"][0]["site"][1] == line, found
        choices[lib] = dict(summary=index["summary"], definition=found["rows"][0])
    missing = open_hbp("contrib/hbhttpd/hbhttpd.hbp", "httpd-no-ssl")
    assert "Cannot find hbssl.hbc" in missing["refusal"], missing
    assert cli("packages", "--name", "hbssl", profile="hbhttpd")["observed"] == 1

    root = AREA / "consumer"
    root.mkdir()
    (root / "app.hbp").write_text("hbnf.hbc\nmain.prg\n")
    (root / "tip.hbp").write_text("hbtip.hbc\nmain.prg\n")
    (root / "main.prg").write_text("PROCEDURE Main()\n   ? ft_GCD( 6, 9 )\n   RETURN\n")
    assert open_hbp("app.hbp", "app", *package("hbnf"), root=root)["summary"]["accepted"] == 1
    assert open_hbp("tip.hbp", "tip", *package("hbtip"), *package("hbunix"),
                    root=root)["summary"]["accepted"] == 1
    linux_packages = cli("packages", root=root, profile="tip")["rows"]
    assert {Path(row["file"]).name for row in linux_packages} == {"hbtip.hbc", "hbunix.hbc"}, linux_packages
    pp_gap = cli("callers", "--name", "ft_GCD", root=root, profile="app")
    assert pp_gap["state"] == "current" and pp_gap["observed"] == 0, pp_gap
    (root / "main.prg").write_text("PROCEDURE Main()\n   LOCAL nResult := ft_GCD( 6, 9 )\n   ? nResult\n   RETURN\n")
    assert cli("update", root=root, profile="app")["summary"]["collected"] == 1
    uses = cli("callers", "--name", "ft_GCD", root=root, profile="app")
    assert uses["observed"] == 1, uses
    call, = uses["rows"]
    assert call["conclusion"] == "external_unresolved", call
    hbnf_package, = cli("packages", root=root, profile="app")["rows"]
    assert Path(hbnf_package["file"]).name == "hbnf.hbc"
    assert cli("functions", "--name", "ft_GCD", root=root, profile="app")["observed"] == 0
    unrelated = AREA / "unrelated"
    unrelated.mkdir()
    (unrelated / "main.prg").write_text("PROCEDURE Main()\n   RETURN\n")
    cli("init", "--file", "main.prg", root=unrelated)
    assert cli("index", root=unrelated)["summary"]["accepted"] == 1
    mains = [cli("functions", "--name", "Main", root=base, profile=view)["rows"][0]
             for base, view in ((root, "app"), (unrelated, None))]
    assert mains[0]["id"] != mains[1]["id"] and mains[0]["site"][0] != mains[1]["site"][0]
    before = cli("status", profile="hbnf")
    (root / "main.prg").write_text("PROCEDURE Main()\n   ? ft_GCD( 12, 9 )\n   RETURN\n")
    assert cli("update", root=root, profile="app")["summary"]["collected"] == 1
    after = cli("status", profile="hbnf")
    assert before["snapshot"] == after["snapshot"] and after["state"] == "current"
    assert cli("update", profile="hbnf")["summary"]["reused"] == 99
    return dict(batch=batch, choices=choices, missing_optional=missing["refusal"], consumer_call=call,
                consumer_package=hbnf_package, pp_origin_gap=pp_gap, linux_packages=linux_packages, homonyms=mains,
                library_snapshot=after["snapshot"])



def main():
    run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
         "--compiler-source", CORE], nice=False)
    requested = {"22": capture22, "23": libraries23}
    result = requested[sys.argv[2]]()
    db_size = sum(p.stat().st_size for p in STATE.glob("*/index.sqlite"))
    text = json.dumps(dict(result=result, commands=OUTPUT, database_bytes=db_size), ensure_ascii=False, indent=2)
    print(text.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
