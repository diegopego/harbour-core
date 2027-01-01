"""Witnesses of an actual GCC / GNU ld construction. No console readers."""
from pathlib import Path
import json
import re

import archive
import coordinator
import elf64
from capture import fingerprint
from live import digest
from transport import require


def remember(inputs, paths):
    for p in paths:
        path = str(Path(p).absolute())
        value = fingerprint(path)["sha256"]
        require(inputs.setdefault(path, value) == value, "entrada alterada")


def prerequisites(path, expected):
    # GCC -MD / GNU ld --dependency-file, one unescaped rule, simple paths only.
    first = path.read_text().partition("\n\n")[0].replace("\\\n", " ")
    target, sep, names = first.partition(":")
    items = names.split()
    require("\n" not in first.rstrip() and sep and target == str(expected) and items and
            all(re.fullmatch(r"/[a-zA-Z0-9_./+-]+", x) for x in items), "depfile incompatível")
    return items


def execute(folder, cfg, seen, plan, inputs, names):
    work, binary = folder / "work", folder / "program"
    baseline = coordinator.invoke(folder, cfg, seen, control=True)
    work.rename(folder / "control")
    binary.rename(folder / "baseline")
    archives = []
    if names:
        lib = Path(cfg["binary"]).parents[3] / "lib/linux/gcc"
        require(len(set(names)) == len(names), "archive repetido")
        for name in names:
            path = lib / name
            require(re.fullmatch(r"lib[A-Za-z0-9_+-]+[.]a", name) and path.resolve() == path
                    and path.is_file(), "archive fora da instalação")
            remember(inputs, [path])
            archives.append(archive.instrument(path, folder / name, folder / "member.tmp"))
        remember(inputs, ["/usr/bin/bwrap"])
        (folder / "archives.json").write_text(json.dumps([a for a, rows in archives]))
    actual = coordinator.invoke(folder, cfg, seen)
    require(plan["planned"] and all(plan[k] == actual[k] for k in
            ("protocol", "origin", "planned_units", "compiler_options", "c", "tool", "files", "cwd")),
            "plano e execução divergentes")
    commands = {}
    dep = folder / "ld.d"
    for phase, extra in (("compile", "-MD"), ("link", "-Wl,--dependency-file=" + str(dep))):
        for role in ("control", "observed"):
            key = role + "-" + phase
            cmd = json.loads((folder / (key + ".json")).read_bytes())
            protocol = 2 if names and key == "observed-link" else 1
            require(cmd["protocol"] == protocol and cmd["status"] == 0 and cmd["argv"][0] == "/usr/bin/gcc"
                    and not any(x.startswith("@") for x in cmd["argv"]), "execução GCC inválida")
            commands[key] = cmd
        ref = commands["control-" + phase]
        require(cmd["cwd"] == ref["cwd"] and cmd["argv"].count(extra) == 1 and
                [x for x in cmd["argv"] if x != extra] == ref["argv"], "GCC diferente do controle")
    cc, link = commands["observed-compile"], commands["observed-link"]
    require(cc["cwd"] == str(work) and cc["argv"][1] == "-c", "compilação fora da área")
    flags = [x for x in cc["argv"][2:] if x.startswith("-") and x != "-MD"]
    sources = [x for x in cc["argv"][2:] if not x.startswith("-")]
    require(set(actual["c"]) <= set(sources) and all(Path(s).suffix == ".c" and
            (s in actual["c"] or Path(s).parent == work) for s in sources), "universo C divergente")
    loaded = prerequisites(dep, binary)
    objects = {o["path"]: o for o in link["objects"]}
    require(len(objects) == len(link["objects"]) == len(sources) and
            set(objects) == {str(work / Path(s).with_suffix(".o").name) for s in sources},
            "colisão ou omissão de objeto")
    remember(inputs, [*loaded, cfg["binary"], *seen["files"], coordinator.LAB / "hbmk2",
                      "/usr/bin/gcc", "/usr/bin/ld", "/usr/bin/objcopy"])
    for source in sources:
        obj = work / Path(source).with_suffix(".o").name
        rec = objects[str(obj)]
        deps = prerequisites(obj.with_suffix(".d"), obj.name)
        require(deps[0] == source and loaded.count(str(obj)) == link["argv"].count(str(obj)) == 1
                and rec["after"] == inputs[str(obj)]
                and rec["before"] == fingerprint(obj.with_suffix(".original"))["sha256"]
                == fingerprint(folder / "control" / obj.name)["sha256"], "objeto sem paridade ou contribuição")
        remember(inputs, deps)
        rec.update(source=source, dependencies=deps)
    final, dynamic, alloc = elf64.read(binary, 3)
    require(alloc == elf64.read(folder / "baseline", 3)[2], "seções alocadas divergentes")
    candidates = {}
    require(link["mounts"] == [a for a, rows in archives], "montagem divergente")
    if archives:
        require(loaded == prerequisites(folder / "normal.d", binary), "resolução alterada")
        for a, rows in archives:
            require(a["path"] in loaded and inputs[a["path"]] == a["sha256"]
                    and fingerprint(a["copy"])["sha256"] == a["marked"], "archive divergente")
        control, _, sections = elf64.read(folder / "direct", 3)
        require(sections == alloc, "intervenção alterou alocação")
        require([s for s in control if s["bind"]] == [s for s in final if s["bind"]],
                "símbolos externos alterados")
        candidates = archive.resolve(archives, final, control)
    return (dict(execution=actual, commands=commands, control=baseline,
                 baseline=fingerprint(folder / "baseline"), allocated=digest(alloc)),
            objects, flags, final, dynamic, candidates)


def unique(symbols, name):
    hits = [s for s in symbols if s["name"] == name]
    return hits[0] if len(hits) == 1 else None


def marker(rec, symbols, sym, final):
    label = rec["marks"].get(str(symbols.index(sym)))
    mark = unique(final, label)
    require(mark and mark["bind"] == 0 and mark["section"], "marcador local ausente")
    return mark


def table(data, rec, abi, final, dynamic):
    path = Path(rec["path"])
    syms, _, _ = elf64.read(path.with_suffix(".original"), 1)
    marked, rels, _ = elf64.read(path, 1)
    tab = unique(syms, "symbols_table")
    require(tab and tab["bind"] == 0 and tab["type"] == 1 and tab == unique(marked, tab["name"]),
            "tabela local não demonstrada")
    base = marker(rec, syms, tab, final)
    require(any(s["name"] == tab["name"] and s["value"] == base["value"] and
                s["size"] == tab["size"] and s["section"] == base["section"] for s in final),
            "tabela ausente no produto")
    slots = {}
    for key, symbol in data["symbols"].items():
        if "slot" not in symbol:
            continue
        offset = symbol["slot"] * abi["stride"] + abi["field"]
        require(0 <= offset <= tab["size"] - 8, "slot fora da tabela")
        rel = rels.get((tab["section"], tab["value"] + offset))
        sym = None
        if rel and rel["static"] and rel["kind"] == 1 and rel["addend"] == 0:
            sym = marked[rel["symbol"]]
        entry = dict(slot=symbol["slot"], relocation=rel, elf_symbol=sym,
                     location=base["value"] + offset, marker=base)
        slots[key] = dict(entry=entry, symbol=symbol, selection=None)
        if not sym or sym["bind"] != 1 or sym["index"] or symbol.get("deferred"):
            continue
        dst = unique(final, sym["name"])
        fix = dynamic.get(("", entry["location"]))
        if (dst and dst["section"] == ".text" and dst["bind"] == 1 and dst["type"] == 2
                and fix and fix["kind"] == 8 and not fix["symbol"] and fix["addend"] == dst["value"]):
            entry.update(final=dst, relative=fix)
    return tab, slots


def join(units, objects, final):
    providers = {}
    for rec in objects.values():
        obj = Path(rec["path"])
        syms = elf64.read(obj.with_suffix(".original"), 1)[0]
        marked = elf64.read(obj, 1)[0]
        for sym in syms:
            if sym["bind"] != 1 or sym["type"] != 2 or sym["section"] != ".text" or not sym["size"]:
                continue
            mark = marker(rec, syms, sym, final)
            if sym == unique(marked, sym["name"]):
                providers.setdefault(sym["name"], []).append((rec, sym, mark))
    for unit in units.values():
        for slot in unit["slots"].values():
            entry = slot["entry"]
            dst = entry.get("final")
            if not dst or len(providers.get(dst["name"], [])) != 1:
                continue
            (rec, definition, mark), = providers[dst["name"]]
            if (mark["value"], mark["section"], definition["size"]) == (dst["value"], ".text", dst["size"]):
                slot["selection"] = dict(symbol=dst["name"], object=rec["path"], object_sha256=rec["after"],
                                         definition=definition, marker=mark, address=dst["value"])
