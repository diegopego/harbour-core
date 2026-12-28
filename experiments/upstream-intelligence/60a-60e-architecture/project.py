"""Experimental hbmk2 build sessions and GNU ELF64/x86-64 link witness."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from time import perf_counter

from facts import calls, read_facts

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
FIXTURES = LAB.parent / "56-60-values/fixtures"


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def identity(record):
    return sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def fixture(area):
    area.mkdir()
    for name in ("app.hbp", "app.hbm", "app.hbc", "independent.prg", "profile.ch"):
        shutil.copyfile(LAB / "fixtures" / name, area / name)
    for name in ("main.prg", "middle.prg", "leaf.prg"):
        shutil.copyfile(FIXTURES / name, area / name)


def run_build(area, hbmk, work, *, alternate=False, analysis=True, jobs=2, compiler_only=False):
    work.mkdir(exist_ok=True, parents=True)
    (work / "session-status.json").write_text(json.dumps({"complete": False}))
    before = {path.name: path.stat().st_mtime_ns for path in work.glob("*.c")}
    units = [name for name in ("main", "middle", "leaf", "alternate", "independent")
             if (area / (name + ".prg")).is_file()]
    receipt_file = work / "receipt.json"
    if receipt_file.is_file():
        previous = json.loads(receipt_file.read_text())
        if previous["profile"] != ("alternate" if alternate else "standard"):
            raise ValueError("use a separate work directory for each profile")
        dirty = {name for name in units if digest(area / (name + ".prg")) !=
                 previous["inputs"].get(name + ".prg")}
        # Explicit dependency of the reviewed fixture. hbmk2's own dependency
        # check is timestamp-based and can miss edits within the same second.
        if digest(area / "profile.ch") != previous["inputs"].get("profile.ch"):
            dirty.add("independent")
        for name in dirty:
            for extension in (".c", ".o", ".c.hbci8b"):
                (work / (name + extension)).unlink(missing_ok=True)
        if (dirty or set(units) != set(previous["units"])) and (work / "app").is_file():
            history = work / "previous-products" / previous["build"]
            history.mkdir(parents=True, exist_ok=True)
            for name in ("app", "app.map"):
                (work / name).replace(history / name)
    for name in ("leaf", "alternate"):
        if name not in units:
            for extension in (".c", ".o", ".c.hbci8b"):
                (work / (name + extension)).unlink(missing_ok=True)
    environment = dict(PATH=os.defpath, LC_ALL="C", TZ="UTC", TMPDIR=str(work),
                       HB_INSTALL_PREFIX=str(ROOT),
                       HB_INSTALL_BIN=str(hbmk.parent), HB_INSTALL_INC=str(ROOT / "include"),
                       HB_INSTALL_LIB=str(ROOT / "lib/linux/gcc"))
    if analysis:
        environment["HBCI8B"] = "1"
    recipe = [str(hbmk), "app.hbp", "-trace", "-map", f"-workdir={work}",
              f"-o{work / 'app'}", f"-jobs={jobs}", "-head=full"]
    if alternate:
        recipe.append("-DALTERNATE")
    if compiler_only:
        recipe.append("-hbraw")
    started = perf_counter()
    proc = subprocess.run(recipe, cwd=area, env=environment, capture_output=True,
                          text=True, timeout=90)
    duration = (perf_counter() - started) * 1000
    trace = proc.stdout + proc.stderr
    (work / "trace.log").write_text(trace)
    compiled = [name for name in units if (work / (name + ".c")).is_file() and
                (work / (name + ".c")).stat().st_mtime_ns != before.get(name + ".c")]
    (work / "session-status.json").write_text(json.dumps({"complete": proc.returncode == 0,
                                                         "compiled": compiled, "status": proc.returncode}))
    return proc, {"recipe": recipe, "compiled": compiled, "units": units, "ms": duration,
                  "trace": trace, "profile": "alternate" if alternate else "standard"}


def manifest(area, work, session, *, retain_receipt=True):
    commands = [line for line in session["trace"].splitlines() if
                line.startswith(("gcc ", "('", "("))]
    if retain_receipt and not any(line.startswith("gcc ") and "-Wl,-Map," in line for line in commands):
        receipt = work / "receipt.json"
        if receipt.is_file():
            commands = json.loads(receipt.read_text())["commands"]
    tools = {"hbmk2": digest(session["recipe"][0])}
    for name in ("gcc", "ld"):
        tools[name] = subprocess.check_output([name, "--version"], text=True).splitlines()[0]
    record = {"commands": commands, "recipe": session["recipe"], "profile": session["profile"],
              "tools": tools, "inputs": {path.name: digest(path) for path in sorted(area.iterdir())
                                        if path.suffix in (".prg", ".ch", ".hbp", ".hbm", ".hbc")},
              "product": digest(work / "app"), "map": digest(work / "app.map"),
              "units": {name: {ext: digest(work / (name + ext)) for ext in (".o", ".c", ".c.hbci8b")}
                        for name in session["units"]}}
    record["build"] = identity(record)
    if retain_receipt:
        (work / "receipt.json").write_text(json.dumps(record, indent=2))
    return record


def readelf(flag, path):
    return subprocess.check_output(["readelf", flag, path], text=True, env=dict(PATH=os.defpath, LC_ALL="C"))


def extent(text, section, obj):
    matches = re.findall(rf"^ {re.escape(section)}\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+) "
                         rf"{re.escape(str(obj))}$", text, re.M)
    if len(matches) != 1:
        raise ValueError(f"section placement unavailable: {obj} {section}")
    return tuple(int(part, 16) for part in matches[0])


def witness(work, receipt):
    if identity({key: value for key, value in receipt.items() if key != "build"}) != receipt["build"]:
        raise ValueError("inconsistent receipt identity")
    for key, file in (("product", "app"), ("map", "app.map")):
        if digest(work / file) != receipt[key]:
            raise ValueError("artifact does not belong to receipt")
    for name, entries in receipt["units"].items():
        if any(digest(work / (name + ext)) != checksum for ext, checksum in entries.items()):
            raise ValueError("unit does not belong to receipt")
    if "Advanced Micro Devices X86-64" not in readelf("-h", work / "app"):
        raise ValueError("unsupported ELF ABI")
    final_symbols = readelf("-sW", work / "app")
    final_relocs = readelf("-rW", work / "app")
    link_map = (work / "app.map").read_text()
    evidence = []
    for caller, routine, callee, provider in (("main", "MAIN:0", "MYFUNC", "middle"),
                                               ("middle", "MYFUNC:0", "MYFUNC1",
                                                "alternate" if "alternate" in receipt["units"] else "leaf")):
        caller_obj = work / (caller + ".o")
        source = read_facts(work / (caller + ".c.hbci8b"))
        found = [item for item in calls(source)
                 if item["function"] == routine and item["target"] == callee + ":0"]
        if len(found) != 1:
            raise ValueError(f"ambiguous observed call {routine} -> {callee}")
        call = found[0]
        symbols = readelf("-sW", caller_obj)
        table = re.search(r"^\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+OBJECT\s+LOCAL\s+DEFAULT\s+(\d+) symbols_table$", symbols, re.M)
        if not table:
            raise ValueError(f"symbol table unavailable: {caller_obj}")
        start, size, index = table.groups()
        sections = readelf("-SW", caller_obj)
        section_match = re.search(rf"^\s*\[\s*{index}\]\s+(\S+)", sections, re.M)
        if not section_match:
            raise ValueError(f"symbol table section unavailable: {caller_obj}")
        section = section_match[1]
        # ELF64 Harbour HB_SYMB is 32 bytes, with its function union at 16.
        relative = int(start, 16) + 32 * call["slot"] + 16
        symbol = "HB_FUN_" + callee
        relocations = readelf("-rW", caller_obj)
        _, marker, contents = relocations.partition(f"Relocation section '.rela{section}'")
        if not marker:
            raise ValueError(f"symbol table relocations unavailable: {caller_obj}")
        table_relocs = contents.split("Relocation section", 1)[0]
        if int(size) != 32 * len(source["symbols"]) or not re.search(
                rf"^{relative:016x}\s+\S+\s+R_X86_64_64\s+\S+\s+{symbol} \+ 0$", table_relocs, re.M):
            raise ValueError(f"slot relocation unavailable: {symbol}")
        base, length = extent(link_map, section, caller_obj)
        if relative + 8 > length:
            raise ValueError(f"slot outside mapped extent: {symbol}")
        location = base + relative
        address = re.search(rf"^{location:016x}\s+\S+\s+R_X86_64_RELATIVE\s+([0-9a-f]+)$",
                            final_relocs, re.M)
        definition = re.search(rf"^\s*\d+:\s+([0-9a-f]+)\s+\d+\s+FUNC\s+GLOBAL\s+DEFAULT\s+\d+ {symbol}$",
                               final_symbols, re.M)
        provider_obj = work / (provider + ".o")
        text, text_size = extent(link_map, ".text", provider_obj)
        if not address or not definition:
            raise ValueError(f"final relocation or function unavailable: {symbol}")
        target = int(address[1], 16)
        if target != int(definition[1], 16) or not text <= target < text + text_size:
            raise ValueError(f"provider does not match final slot: {symbol}")
        evidence.append(dict(call, build=receipt["build"], state="build_selected",
                             section=section, object=caller_obj.name, relocation=relative,
                             final_slot=location, provider=provider_obj.name, address=target,
                             symbol=symbol))
    return evidence
