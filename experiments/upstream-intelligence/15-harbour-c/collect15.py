"""Execute duas rodadas da matriz sem tocar no build e no índice existentes."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import importlib.util
import json
import platform
import re
import shutil
import sys

ROOT, AREA = map(Path, sys.argv[1:3])
LAB = Path(__file__).resolve().parent
EXPERIMENTS = LAB.parent
sys.path.insert(0, str(EXPERIMENTS / "14-class-messages"))

from collect14 import build, collect, old
from evidence import evidence
from evaluate14 import dbedit_control
from relations import project

import native

FIX = LAB / "fixtures"
CORE = old.UPSTREAM
REAL = "src/rtl/alert.prg"
DBEDIT = "src/rtl/dbedit.prg"
LIBS = ("hbextern hbdebug hbvm hbrtl hblang hbcpage gtcgi gtpca gtstd gttrm "
        "hbrdd hbuddall hbusrrdd rddntx rddcdx rddnsx rddfpt hbrdd hbhsx hbsix "
        "hbmacro hbcplr hbpp hbcommon m dl rt pcre z gpm").split()
BASE_FLAGS = ("-O3", "-W", "-Wall", "-pipe")
MACROS = {"HB_FUNC", "HB_FUNCNAME", "HB_FUNC_EXTERN", "HB_FUNC_STATIC"}
INPUTS = ("src/compiler/genc.c", "src/compiler/gencc.c", "src/compiler/hbmain.c", "src/compiler/hbcomp.c",
          "src/vm/hvm.c", "src/rtl/gtapi.c", "include/hbdefs.h", "include/hbinit.h",
          "include/hbvmpub.h", "include/hbgtcore.h", "include/std.ch",
          "config/linux/gcc.mk", "config/rules.mk", "utils/hbmk2/hbmk2.prg")


def snapshot():
    spec = importlib.util.spec_from_file_location("snapshot10", EXPERIMENTS / "10-codex-queries/snapshot.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.snapshot()


def normalized(value, folder):
    return native.command_labels([value], [(folder, "<rodada>"), (ROOT, "<checkout>")])[0]


def channel(path):
    return old.channel(path.read_bytes())


def blob(path):
    data = (ROOT / path).read_bytes()
    assert old.run(["git", "cat-file", "blob", f"{CORE}:{path}"], ROOT).stdout == data, path
    return old.channel(data)


def compile_c(path, obj, folder, flags):
    dep = obj.with_suffix(".d")
    maps = [f"-ffile-prefix-map={ROOT}=.", f"-ffile-prefix-map={folder}=/up15"]
    cmd = ["gcc", *flags, "-g3", *maps, "-MD", "-MF", dep, "-c", path, "-o", obj]
    old.run(cmd, folder)
    deps = {}
    for item in native.dependencies(dep):
        p = (folder / item).resolve()
        key = normalized(p, folder)
        deps[key] = channel(p)
        if p.is_relative_to(ROOT / "include") and p.name != "hbverbld.h":
            assert deps[key] == blob(p.relative_to(ROOT).as_posix())
    stripped = obj.with_suffix(".nodebug")
    old.run(["objcopy", "--strip-debug", obj, stripped], folder)
    return dict(object=obj.name, sha256=channel(obj)["sha256"], without_debug=channel(stripped),
                command=[normalized(x, folder) for x in cmd], dependencies=deps)


def scan(cwd, unit, profile, flags, b, c, cbstart, folder, abi):
    case, messages, trace, pos = collect(b, c, cbstart, cwd, unit, profile, flags)
    base = {key: case[key] for key in ("valid", "parity", "B_equals_C", "files", "revision", "runs",
                                      "flow_hashes", "calls_stream", "message_stream", "return_count")}
    base.update(unit=unit, path=(cwd / unit).relative_to(ROOT).as_posix(), profile=profile,
                options=[normalized(x, folder) for x in case["options"]])
    assert all(all(row.values()) for row in base["parity"].values()), (unit, base["parity"])
    assert all(base["B_equals_C"].values()), (unit, base["B_equals_C"])
    uses = evidence(case, trace, pos)
    targets = {u["expression"] for u in uses}
    events = {row["event"]: row for part in ("select", "operation", "final", "association", "symbol")
              for row in trace[part] if part not in ("select", "operation") or row["expression"] in targets}
    owners = {f["id"]: f for f in case["functions"] if f["accepted"] and not f["synthetic"]}
    for u in uses:
        if owner := owners.get(u["owner"]):
            u["owner_function"] = dict(id=owner["id"], name=owner["registered_name"], origin=owner["origin"])
        if declaration := owners.get(u["declaration"]):
            u["local_declaration"] = dict(id=declaration["id"], name=declaration["registered_name"],
                                          origin=declaration["origin"])
        for key in ("selections", "operations"):
            u[key] = [events[event] for event in u[key]]
        for key in ("final", "association"):
            if u.get(key):
                u[key] = events[u[key]]
    base["uses"] = uses
    # A e C já foram comparados por bytes. O objeto deriva do C oficial A.
    compiled = None
    if case["valid"] and profile == "original":
        directory = c / f"{Path(unit).stem}-{profile}"
        source = directory / "A" / Path(unit).with_suffix(".c").name
        obj = folder / Path(unit).with_suffix(".o").name
        compiled = compile_c(source, obj, folder, C_FLAGS)
        base["generated"] = native.table(source, obj, C_FLAGS, abi, folder)
        for use in uses:
            if use.get("symbol") is None or len(use["selections"]) != 1:
                continue
            selection = use["selections"][0]
            assert selection["symbol"] == use["symbol"]
            slot = selection["slot"]
            if slot < len(base["generated"]["rows"]):
                row = base["generated"]["rows"][slot]
                if row["name"] == use["name"]:
                    use["table_slot"] = slot
                    owner_name = use.get("owner_function", {}).get("name")
                    generated_owners = {r["c_symbol"] for r in base["generated"]["rows"]
                                        if r["name"] == owner_name and r["c_symbol"]}
                    use["generated_pushes"] = [op for op in base["generated"]["pushes"] if
                        op["slot"] == slot and op["owner"] in generated_owners]
    elif not case["valid"]:
        directory = c / f"{Path(unit).stem}-{profile}"
        base["diagnostic"] = (directory / "A/captured.stderr").read_text()
    return base, compiled, (case, messages, trace, pos)


def providers(inputs, folder):
    catalog, objects, macros = [], {}, {}
    for source in inputs:
        path = ROOT / source
        obj = folder / path.with_suffix(".o").name
        objects[obj.name] = compile_c(path, obj, folder, C_FLAGS)
        lines = {}
        for file, line, text in native.cpp(path, C_FLAGS, folder):
            if file == str(path):
                lines[line] = text.strip()
            if file == str(ROOT / "include/hbdefs.h") and text.startswith("#define "):
                macro = text.split()[1].split("(")[0]
                if macro in MACROS:
                    entry = dict(path="include/hbdefs.h", line=line, definition=text)
                    assert macro not in macros or macros[macro] == entry
                    macros[macro] = entry
        rows = native.definitions(path, obj, C_FLAGS, folder, source, old.channel, lines)
        catalog.extend(dict(row, object=obj.name, object_sha256=objects[obj.name]["sha256"]) for row in rows)
    return catalog, objects, macros


def archive(folder, name, members):
    old.run(["ar", "rcsD", name, *members], folder)
    return dict(filename=name, bytes=channel(folder / name), members={
        member: old.channel(old.run(["ar", "p", name, member], folder).stdout) for member in members})


def linked(folder, name, objects, archives, watch, execute=False):
    mapfile = folder / (name + ".map")
    executable = folder / name
    watches = [f"--trace-symbol={symbol}" for symbol in sorted(watch)]
    cmd = ["gcc", *objects, *archives, f"-L{old.LIB}", "-Wl,--start-group",
           *(f"-l{lib}" for lib in LIBS), "-Wl,--end-group",
           "-Wl," + ",".join(["-Map", mapfile.name, *watches]), "-o", executable.name]
    result = old.run(cmd, folder, check=False)
    mapping = mapfile.read_text().splitlines() if mapfile.exists() else []
    trace = result.stderr.decode().splitlines()
    selected = {}
    if result.returncode == 0:
        syms, _ = native.elf(executable, folder, read_relocations=False)
        for symbol, caller in sorted(watch.items()):
            suffix = f": definition of {symbol}"
            definitions = [line.removesuffix(suffix).split(": ", 1)[-1]
                           for line in trace if line.endswith(suffix)]
            if len(definitions) == 1:
                claim = native.link_claim(symbol, caller, definitions[0], trace, mapping, syms)
                if claim:
                    claim["provider"] = normalized(claim["provider"], folder)
                    claim["contribution"][2] = claim["provider"]
                    selected[symbol] = claim
    core_shadow = [member for member in ("alert.o", "colorind.o", "gtfunc.o")
                   if any(f"libhbrtl.a({member})" in line for line in mapping)]
    report = dict(input_objects={obj: channel(folder / obj)["sha256"] for obj in objects},
                  command=[normalized(arg, folder) for arg in cmd], status=result.returncode,
                  selected=selected, map_present=bool(mapping), core_shadow=core_shadow,
                  trace=[normalized(line, folder) for line in trace if "symbol" in line or
                         "reference to" in line or "definition of" in line])
    if result.returncode == 0:
        report["binary"] = channel(executable)
    if execute and result.returncode == 0:
        run = old.run([executable], folder, check=False, HB_GT="STD")
        report["execution"] = dict(status=run.returncode, stdout=run.stdout.decode(), gt="STD", stderr=old.channel(run.stderr))
    return report


def external(case):
    if "generated" not in case:
        return {}
    return {row["c_symbol"]: case["object"] for row in case["generated"]["rows"]
            if (sym := row["elf_symbol"]) and sym["section"] == "UND"}


def existing_archive(folder):
    path = old.LIB / "libhbrtl.a"
    existing = {}
    for member in ("alert.o", "colorind.o", "gtfunc.o"):
        raw = old.run(["ar", "p", path, member], folder).stdout
        local = ROOT / "src/rtl/obj/linux/gcc" / member
        file = folder / ("preexisting-" + member)
        file.write_bytes(raw)
        sections = native.read("readelf", "-SW", file, cwd=folder)
        existing[member] = dict(member_bytes=old.channel(raw), matches_build_object=raw == local.read_bytes(),
                                dwarf=".debug_info" in sections)
    return existing


def run_round(folder):
    inherited, b, c, cbstart = build(folder)
    abi = native.layout(folder, C_FLAGS)
    cases, objects, controls = [], {}, {}
    for label, cwd, unit, profile in [
        ("fixture", FIX, "bridge.prg", "original"),
        ("local", FIX, "local.prg", "original"),
        ("late", FIX, "deferred.prg", "original"),
        ("driver", FIX, "driver.prg", "original"),
        ("real", ROOT, REAL, "original"),
        ("dbedit", ROOT, DBEDIT, "regressao"),
        ("calls", EXPERIMENTS / "13-function-references/fixtures", "direct.prg", "regressao"),
        ("messages", EXPERIMENTS / "14-class-messages/fixtures", "minimal.prg", "regressao"),
        ("invalid", EXPERIMENTS / "13-function-references/fixtures", "invalid.prg", "original"),
    ]:
        flags = ("-iinclude",) if cwd == ROOT else (f"-i{ROOT / 'include'}",)
        case, compiled, observed = scan(cwd, unit, profile, flags, b, c, cbstart, folder, abi)
        if compiled:
            case["object"] = compiled["object"]
            objects[compiled["object"]] = compiled
        if label in ("dbedit", "messages"):
            projected = project(*observed)
            if label == "dbedit":
                controls["dbedit"] = dbedit_control(observed[0], projected, (ROOT / unit).read_bytes())
            else:
                controls["messages"] = projected["messages"]
        cases.append(case)
        print(f"{folder.name} {unit}: {len(case['uses'])} ocorrências", flush=True)
    fixture, local, late, _, real, *_ = cases
    sources = ["src/rtl/colorind.c", "src/rtl/gtfunc.c",
               *(p.relative_to(ROOT).as_posix() for p in sorted(FIX.glob("*.c")))]
    catalog, compiled, macros = providers(sources, folder)
    objects.update(compiled)
    archives = {
        name: archive(folder, name, members)
        for name, members in (("libchoice-a.a", ["provider-a.o"]), ("libchoice-b.a", ["provider-b.o"]),
                              ("libobserved.a", ["colorind.o", "gtfunc.o"]))
    }
    eligible = {row["symbol"]["name"] for row in catalog if row["symbol"]["bind"] == "GLOBAL"}
    probe = {sym: obj for sym, obj in external(fixture).items() if sym in eligible}
    winners = {sym: obj for sym, obj in external(real).items() if sym in eligible}
    # Também observe candidatos para chamadas C internas do wrapper, pela relocação
    # dentro do intervalo ELF do wrapper. O mapa pode deixar algumas sem prova.
    internal = {call["name"]: row["object"] for row in catalog if row["symbol"]["name"] in winners
                for call in row["calls"] if call["relocations"] and call["name"] not in winners}
    links = {
        "a": linked(folder, "run-a", [fixture["object"], local["object"]],
                    ["libchoice-a.a", "libchoice-b.a"], probe, execute=True),
        "b": linked(folder, "run-b", [fixture["object"], local["object"]],
                    ["libchoice-b.a", "libchoice-a.a"], probe, execute=True),
        "ausente": linked(folder, "run-missing", [fixture["object"], local["object"]], [], probe),
        "adiada": linked(folder, "run-deferred", ["driver.o", late["object"]], [], external(late)),
    }
    # --trace-symbol identifica o membro do archive como origem da referência.
    watches = dict(winners)
    watches.update({name: f"libobserved.a({obj})" for name, obj in internal.items()})
    links["alert"] = linked(folder, "run-alert", ["driver.o", real["object"]], ["libobserved.a"], watches)
    for link in links.values():
        for claim in link["selected"].values():
            match = re.fullmatch(r"(.*)\(([^()]+)\)", claim["provider"])
            if match and match[1] in archives:
                archive_data = archives[match[1]]
                member = archive_data["members"][match[2]]
                assert member["sha256"] == objects[match[2]]["sha256"]
                claim.update(archive=match[1], member=match[2], archive_sha256=archive_data["bytes"]["sha256"],
                             object_sha256=member["sha256"])
            elif match and match[1].startswith("<checkout>/"):
                path = ROOT / match[1].removeprefix("<checkout>/")
                member = old.run(["ar", "p", path, match[2]], folder).stdout
                claim.update(archive=match[1], member=match[2], archive_sha256=channel(path)["sha256"],
                             object_sha256=old.sha256(member))
    return dict(cases=cases, definitions=catalog, objects=objects, archives=archives, links=links,
                abi=abi, macros=macros, regression=controls, observer=inherited,
                preexisting=existing_archive(folder))


def main():
    from evaluate15 import evaluate
    assert sys.argv[3:] in ([], ["--record"])
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    assert not old.git("diff", "--name-only", CORE, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    before = snapshot()
    rounds = []
    try:
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            data = run_round(folder)
            data["environment"] = dict(core=CORE, architecture=platform.machine(), libc=list(platform.libc_ver()),
                versions={tool: old.run([tool, "--version"], ROOT).stdout.decode().splitlines()[0]
                          for tool in ("gcc", "clang", "ld", "ar", "bison", "python3")},
                harbour=channel(old.BIN), inputs={p: blob(p) for p in INPUTS},
                core_libraries={p.name: channel(p) for p in sorted(old.LIB.glob("*.a")) if p.stem[3:] in LIBS})
            data["schema"] = 1
            data["evaluation"] = evaluate(data)
            rounds.append(data)
    finally:
        assert before == snapshot(), "Checkout, índice ou ignorados mudaram durante a execução"
    first, second = rounds
    assert first == second, [key for key in first if first[key] != second[key]]
    payload = encode(first)
    replay = encode(dict(rounds=2, identical=True, sha256=sha256(payload).hexdigest(),
                         ignored_files_checked=before["ignored_count"]))
    for name, content in (("observations.json.gz", gzip.compress(payload, mtime=0)), ("repeat.json", replay),
                          ("summary.json", encode(first["evaluation"]))):
        path = LAB / "results" / name
        if sys.argv[3:]:
            path.write_bytes(content)
        else:
            assert path.read_bytes() == content, f"Resultado publicado divergente: {name}"
    print(replay.decode(), end="")


def encode(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


C_FLAGS = (*BASE_FLAGS, f"-I{ROOT / 'include'}")

if __name__ == "__main__":
    main()
