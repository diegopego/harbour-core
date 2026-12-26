"""Check public commands against real recipes and disposable projects."""
import json
from pathlib import Path
import shutil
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
    assert pp_gap["state"] == "current" and pp_gap["observed"] == 1 and pp_gap["rows"][0]["site"][1:] == [2, 6], pp_gap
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
                consumer_package=hbnf_package, pp_output_origin=pp_gap, linux_packages=linux_packages, homonyms=mains,
                library_snapshot=after["snapshot"])



def direct(profile, unit, *options):
    cli("init", "--file", unit, "-I", "include", *options, profile=profile)
    return cli("index", "--details", profile=profile)


def compact_index(answer):
    return dict(summary=answer["summary"], refusal=answer.get("refusal"),
                units=[{key: row[key] for key in ("unit", "result", "cause", "diagnostic", "counts")
                        if key in row} for row in answer["units"]])


def reserved24():
    first = {}
    path = "contrib/hbblink/hbblink.hbp"
    lib = open_hbp(path, "reserved-blink")
    first[path] = dict(index=compact_index(lib), catalog=cli("functions", "--name", "BliDbgHan",
                                                            profile="reserved-blink"))
    for name in ("clsdata", "clsscope", "clsccast"):
        unit = f"tests/{name}.prg"
        profile = "reserved-" + name
        answer = direct(profile, unit)
        first[unit] = dict(index=compact_index(answer), status=cli("status", "--unit", unit, profile=profile),
                           dependencies=cli("dependencies", "--unit", unit, profile=profile))
    return first


def tools24():
    util = {}
    for name in ("hbtest", "hbi18n", "hbmk2"):
        base = f"utils/{name}/{name}"
        util[name] = compact_index(open_hbp(base + ".hbp", name))
    assert util["hbtest"]["summary"]["accepted"] >= 10, util["hbtest"]
    assert util["hbi18n"]["summary"]["accepted"] == 1, util["hbi18n"]
    definition, = cli("functions", "--name", "Main_MATH", profile="hbtest")["rows"]
    inverse, = cli("callers", "--name", "Main_MATH", profile="hbtest")["rows"]
    assert definition["site"][1] == 52 and inverse["site"][1] == 149, (definition, inverse)
    assert inverse["conclusion"] == "external_candidate", inverse
    # This compilation is explicitly direct and has no claim about the hbmk2 build.
    util["hbmk2-direct"] = compact_index(direct("hbmk2-direct", "utils/hbmk2/hbmk2.prg",
                                              "-D", "HBMK_USE_CUSTMAIN", "-D", "HBMK_WITH_BUILTIN_HEADERS_ALL"))

    tests, mains, shared = {}, [], {}
    for name in ("cls", "clasinh", "dupvars"):
        unit = f"tests/{name}.prg"
        profile = "test-" + name
        tests[name] = compact_index(direct(profile, unit))
        status = cli("status", "--unit", unit, profile=profile)
        assert status["coverage"] == "partial", status
        if name == "dupvars":
            assert status["rows"][0]["state"] == "refused", status
            assert "duplicate" in status["rows"][0]["reason"].lower() or "follows" in status["rows"][0]["reason"].lower(), status
        else:
            mains.append(cli("functions", "--name", "Main", profile=profile)["rows"][0])
            shared[name] = cli("impact", "--unit", "include/hbclass.ch", profile=profile)["rows"]
            assert any(item.get("unit", "").endswith(unit) for item in shared[name]), shared
    assert len({item["id"] for item in mains}) == 2, mains
    example = "contrib/hbtip/tests/base64.prg"
    examples = {example: compact_index(direct("example-base64", example))}
    assert examples[example]["summary"]["accepted"] == 1, examples
    assert cli("callers", "--name", "TIPEncoder", profile="example-base64")["observed"] == 1
    for name in ("url", "mimetype"):
        unit = f"contrib/hbtip/tests/{name}.prg"
        examples[unit] = compact_index(direct("example-" + name, unit))
    reserve = reserved24()
    found, = reserve["contrib/hbblink/hbblink.hbp"]["catalog"]["rows"]
    assert found["site"][1] == 87, found
    assert sum(row["index"]["summary"]["accepted"] for key, row in reserve.items()
               if key.startswith("tests/")) >= 2, reserve
    return dict(util=util, inverse=inverse, definition=definition, tests=tests, mains=mains,
                shared_ch=shared, examples=examples, reserved=reserve)



def application25():
    root = AREA / "app"
    root.mkdir()
    for path in (TOOL / "examples/app").iterdir():
        shutil.copyfile(path, root / path.name)

    def app(*args, profile="standard", code=0):
        return cli(*args, root=root, profile=profile, code=code)

    def gather(*args, profile="standard"):
        result = app("update", "--details", *args, profile=profile)
        return dict(snapshot=result["snapshot"], summary=result["summary"],
                    units={Path(row["unit"]).name: row["result"] for row in result["units"]})

    def project_rows(value):
        return [dict(name=row.get("name"), kind=row.get("kind"),
                     site=row["site"][1:], file=Path(row["site"][0]).name,
                     conclusion=row.get("conclusion"))
                for row in value["rows"]]

    passive = app("inventory", profile=None)
    assert passive["families"]["(raiz)"][".prg"] == 3, passive
    first = open_hbp("standard.hbp", "standard", *package("hbnf"), root=root)
    assert first["summary"]["accepted"] == 2 and first["summary"]["excluded"] == 1, first
    assert app("status", "--unit", "orphan.PRG")["observed"] == 0
    assert open_hbp("audit.hbp", "audit", *package("hbnf"), root=root)["summary"]["accepted"] == 2
    ambiguity = app("status", profile=None, code=3)
    assert "ambíguos" in ambiguity["reason"], ambiguity
    hbc = app("packages", "--name", "hbnf")
    assert hbc["observed"] == 1 and hbc["rows"][0]["conclusion"] == "hbmk2_configuration", hbc
    definition = app("functions", "--name", "Combine")
    uses = app("callers", "--name", "Combine")
    external = app("uses", "--name", "ft_GCD")
    header = app("impact", "--unit", "app.ch")
    assert definition["observed"] == uses["observed"] == external["observed"] == header["observed"] == 1
    assert uses["rows"][0]["state"] == "external_candidate" and external["rows"][0]["state"] == "external_unresolved"
    assert app("callers", "--name", "Audit", profile="audit")["observed"] == 1
    assert app("callers", "--name", "Audit")["observed"] == 0
    unchanged = gather()
    assert unchanged["snapshot"] == first["snapshot"] and unchanged["summary"]["reused"] == 2, unchanged

    worker = root / "worker.prg"
    worker.write_text(worker.read_text().replace("ft_GCD( nLeft, nRight )", "ft_GCD( nLeft, Abs( nRight ) )"))
    assert app("uses", "--name", "ft_GCD")["state"] == "stale"
    prg = gather()
    assert prg["units"] == {"main.prg": "reutilizada", "worker.prg": "coletada"}, prg
    assert app("callees", "--name", "Combine")["observed"] == 2

    (root / "app.ch").write_text("#define APP_BONUS 2\n")
    ch = gather()
    assert ch["units"] == {"main.prg": "coletada", "worker.prg": "reutilizada"}, ch
    assert app("status", profile="audit")["state"] == "stale"

    (root / "appopts.hbc").write_text("prgflags=-DAPP_BUILD=2\n")
    cfg = gather()
    assert cfg["summary"]["collected"] == 2
    assert app("callers", "--name", "BuildTwo")["observed"] == 1

    worker.rename(root / "math.prg")
    standard = root / "standard.hbp"
    standard.write_text(standard.read_text().replace("worker.prg", "math.prg"))
    renamed = gather()
    assert renamed["summary"]["accepted"] == 2 and "worker.prg" not in renamed["units"]
    assert app("functions", "--name", "Combine")["rows"][0]["site"][0].endswith("/math.prg")

    (root / "math.prg").unlink()
    standard.write_text(standard.read_text().replace("math.prg\n", ""))
    deleted = gather()
    assert deleted["summary"]["accepted"] == 1 and app("functions", "--name", "Combine")["observed"] == 0
    assert app("callers", "--name", "Combine")["rows"][0]["state"] == "external_unresolved"
    history = app("functions", "--name", "Combine", "--snapshot", first["snapshot"])
    assert history["state"] == "historical" and history["rows"][0]["site"][0].endswith("/worker.prg")
    integrity = app("doctor", "--integrity")["database"]
    assert integrity == {"integrity": ["ok"], "foreign_keys": []}
    return dict(canonical=dict(counts=first["summary"], definition=project_rows(definition),
                               callers=project_rows(uses), library_call=project_rows(external),
                               package_revision=hbc["rows"][0]["revision"]),
                reuse=unchanged, prg=prg, ch=ch, configuration=cfg, renamed=renamed, deleted=deleted,
                history=project_rows(history), ambiguity=ambiguity, integrity=integrity)



def main():
    run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
         "--compiler-source", CORE], nice=False)
    requested = {"22": capture22, "23": libraries23, "24": tools24, "24-reserved": reserved24, "25": application25}
    result = requested[sys.argv[2]]()
    db_size = sum(p.stat().st_size for p in STATE.glob("*/index.sqlite"))
    text = json.dumps(dict(result=result, commands=OUTPUT, database_bytes=db_size), ensure_ascii=False, indent=2)
    print(text.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
