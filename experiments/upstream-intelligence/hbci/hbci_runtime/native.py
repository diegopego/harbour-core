"""Projeções dos formatos públicos de Clang, GCC, readelf e GNU ld."""
from collections import defaultdict
from pathlib import Path
import json
import re
import shlex

from capture import run


def nodes(node):
    if "kind" not in node:
        return
    yield node
    for child in node.get("inner", []):
        yield from nodes(child)


def ast(source, flags, cwd):
    cmd = ["clang", *flags, "-fsyntax-only", "-Xclang", "-ast-dump=json", source]
    return json.loads(run(cmd, cwd).stdout)["inner"]


def location(site, raw):
    offset = site["offset"]
    start = raw.rfind(b"\n", 0, offset) + 1
    return dict(line=raw.count(b"\n", 0, offset) + 1, column=offset - start + 1,
                range=[offset, offset + site["tokLen"]])


def cpp(source, flags, cwd):
    """Linhas físicas mapeadas pelos marcadores do pré-processador GCC."""
    file, line = "", 0
    for row in run(["gcc", *flags, "-E", "-dD", source], cwd).stdout.decode().splitlines():
        marker = re.fullmatch(r'# (\d+) ("[^"]+")(?: \d+)*', row)
        if marker:
            line, file = int(marker[1]), json.loads(marker[2])
        else:
            yield file, line, row
            line += 1


def read(tool, *args, cwd):
    return run([tool, *args], cwd).stdout.decode()


def elf(obj, cwd, *, read_relocations=True):
    sections = {}
    targets = {}
    for line in read("readelf", "-SW", obj, cwd=cwd).splitlines():
        match = re.match(r"\s*\[\s*(\d+)\]\s+(\S+)\s+(\S+)\s+", line)
        if match and int(match[1]):
            index, name, kind = int(match[1]), match[2], match[3]
            sections[index] = name
            if kind in ("REL", "RELA"):
                targets[name] = int(line.split()[-2])
    symbols = {}
    for line in read("readelf", "--syms", "--wide", obj, cwd=cwd).splitlines():
        if line.startswith("Symbol table "):
            symbols.clear()
        cols = line.split(maxsplit=7)
        if len(cols) == 8 and re.fullmatch(r"\d+:", cols[0]):
            number, value, size, kind, bind, visibility, section, name = cols
            section = sections[int(section)] if section.isdecimal() else section
            symbols[int(number[:-1])] = dict(name=name, value=int(value, 16), size=int(size),
                                            kind=kind, bind=bind, visibility=visibility, section=section)
    relocations = []
    if not read_relocations:
        return symbols, relocations
    section = ""
    for line in read("readelf", "-rW", obj, cwd=cwd).splitlines():
        if line.startswith("Relocation section "):
            section = line.split("'")[1]
            continue
        cols = line.split()
        if len(cols) >= 3 and cols[2].startswith("R_X86_64_"):
            index = int(cols[1], 16) >> 32
            symbol = symbols.get(index)
            if symbol:
                addend = int(cols[-1], 16) * (-1 if cols[-2] == "-" else 1)
                relocations.append(dict(section=section, target=sections[targets[section]],
                                        offset=int(cols[0], 16), kind=cols[2], symbol=symbol["name"],
                                        index=index, addend=addend))
    return symbols, relocations


def layout(folder, flags, reader=elf):
    source = folder / "layout.c"
    source.write_text('#include <stddef.h>\n#include "hbvmpub.h"\n'
                      'const char stride[sizeof(HB_SYMB)];\n'
                      'const char field[offsetof(HB_SYMB, value.pFunPtr) + 1];\n')
    obj = folder / "layout.o"
    run(["gcc", *flags, "-c", source, "-o", obj], folder)
    syms, _ = reader(obj, folder)
    sizes = {sym["name"]: sym["size"] for sym in syms.values()}
    return dict(stride=sizes["stride"], field=sizes["field"] - 1)


def table(source, obj, flags, abi, cwd, prg=None):
    raw = source.read_bytes()
    declarations = ast(source, flags, cwd)
    tables = [node for node in declarations if node.get("kind") == "VarDecl"
              and node.get("name") == "symbols_table"]
    assert len(tables) == 1
    initializers = [n for n in tables[0]["inner"] if n["kind"] == "InitListExpr"]
    assert len(initializers) == 1
    rows = initializers[0]["inner"]
    symbols, relocations = elf(obj, cwd)
    [tab] = [sym for sym in symbols.values() if sym["name"] == tables[0]["name"]]
    assert tab["size"] == len(rows) * abi["stride"]
    parts = defaultdict(list)
    for file, line, text in cpp(source, flags, cwd):
        if file == str(source) and text.strip():
            parts[line].append(text.strip())
    expanded = {line: " ".join(text) for line, text in parts.items()}
    result = []
    for slot, row in enumerate(rows):
        name, scope, address, _ = row["inner"]
        [name] = [n for n in nodes(name) if n["kind"] == "StringLiteral"]
        assert address["kind"] == "InitListExpr"
        refs = [n["referencedDecl"]["name"] for n in nodes(address)
                if n["kind"] == "DeclRefExpr" and n["referencedDecl"]["kind"] == "FunctionDecl"]
        assert len(refs) <= 1
        name = json.loads(name["value"])
        line = location(row["range"]["begin"], raw)["line"]
        assert name in expanded[line] and all(ref in expanded[line] for ref in refs), (name, refs, line, expanded[line])
        at = tab["value"] + slot * abi["stride"] + abi["field"]
        rel = [r for r in relocations if r["target"] == tab["section"] and r["offset"] == at]
        assert len(rel) <= 1
        reloc = rel[0] if rel else None
        target = None
        if refs:
            candidates = [s for s in symbols.values() if s["name"] == refs[0]]
            if len(candidates) == 1 and reloc:
                sym = candidates[0]
                named = reloc["symbol"] == sym["name"] and reloc["addend"] == 0
                section_relative = (symbols[reloc["index"]]["kind"] == "SECTION"
                                    and reloc["symbol"] == sym["section"]
                                    and reloc["addend"] == sym["value"] and sym["bind"] == "LOCAL")
                if named or section_relative:
                    target = sym
        decls = []
        for decl in declarations:
            site = decl.get("loc", {}).get("expansionLoc")
            if decl.get("kind") != "FunctionDecl" or decl.get("name") not in refs or not site:
                continue
            if site.get("file", str(source)) != str(source):
                continue
            physical = location(site, raw)
            n = physical["line"]
            start = physical["range"][0]
            decls.append(dict(site=physical, macro=raw[start:physical["range"][1]].decode(),
                              generated=raw.splitlines()[n - 1].decode().strip(),
                              expanded=expanded.get(n)))
        result.append(dict(slot=slot, name=name, line=line, generated=raw.splitlines()[line - 1].decode(),
                           expanded=expanded[line], c_symbol=refs[0] if refs else None, declarations=decls,
                           relocation=reloc, elf_symbol=target))
    operations, embedded = [], {}
    for function in declarations:
        if function.get("kind") != "FunctionDecl":
            continue
        for body in function.get("inner", []):
            if body.get("kind") != "CompoundStmt":
                continue
            expansion = function.get("loc", {}).get("expansionLoc", {})
            original = expansion.get("presumedFile")
            symbol_name = function.get("name")
            if prg and original and Path(original).resolve() == prg:
                line = expansion.get("presumedLine")
                offset = expansion.get("offset")
                column = expansion.get("col")
                physical = prg.read_bytes().splitlines()
                macro = b"HB_FUNC"
                if (line and offset is not None and column and line <= len(physical) and
                        raw[offset:offset + len(macro)] == macro and
                        physical[line - 1][column - 1:column - 1 + len(macro)] == macro):
                    embedded[symbol_name] = dict(language="C_embutido", file=str(prg), line=line,
                                                 column=column, generated_line=location(expansion, raw)["line"])
            for call in nodes(body):
                if call["kind"] != "CallExpr" or len(call.get("inner", [])) != 2:
                    continue
                callee, argument = call["inner"]
                names = [n["referencedDecl"]["name"] for n in nodes(callee) if n["kind"] == "DeclRefExpr"]
                if names not in (["hb_xvmPushFuncSymbol"], ["hb_xvmPushSymbol"]):
                    continue
                refs = [n["referencedDecl"]["name"] for n in nodes(argument) if n["kind"] == "DeclRefExpr"]
                operands = [int(n["value"]) for n in nodes(argument) if n["kind"] == "IntegerLiteral"]
                site = call["range"]["begin"]
                if refs == ["symbols"] and len(operands) == 1 and "offset" in site:
                    line = location(site, raw)["line"]
                    operations.append(dict(owner=function["name"], slot=operands[0], function=names[0],
                                           line=line, generated=raw.splitlines()[line - 1].decode().strip()))
    return dict(table=tab, rows=result, pushes=operations, embedded=embedded)


def dwarf_subprograms(obj, cwd):
    info = read("readelf", "--debug-dump=info", obj, cwd=cwd)
    units = re.split(r"^\s*<\d+><[\da-f]+>: Abbrev Number:.*$", info, flags=re.M)
    tags = re.findall(r"^\s*<\d+><[\da-f]+>: Abbrev Number:([^\n]*)$", info, re.M)
    for tag, body in zip(tags, units[1:], strict=True):
        attrs = dict(re.findall(r"DW_AT_(\w+)\s*:\s*(.*)", body))
        if "DW_TAG_subprogram" in tag and "low_pc" in attrs and "name" in attrs:
            yield dict(name=attrs["name"].split(": ")[-1], file=int(attrs["decl_file"]),
                       line=int(attrs["decl_line"]), address=int(attrs["low_pc"], 16),
                       size=int(attrs["high_pc"], 16))


def line_file(obj, cwd, index):
    raw = read("readelf", "--debug-dump=rawline", obj, cwd=cwd)
    dirs = raw.split("The Directory Table", 1)[1].split("The File Name Table", 1)[0]
    files = raw.split("The File Name Table", 1)[1].split("Line Number Statements", 1)[0]
    directory = {int(m[1]): m[2] for m in re.finditer(r"^\s*(\d+)\s+.*:\s*(\S+)\s*$", dirs, re.M)}
    for m in re.finditer(r"^\s*(\d+)\s+(\d+)\s+.*:\s*(\S+)\s*$", files, re.M):
        if int(m[1]) == index:
            return str(Path(directory[int(m[2])]) / m[3])
    raise ValueError(f"Índice DWARF ausente: {index}")


def definitions(source, obj, flags, cwd, label, channel, cpp_rows):
    raw = source.read_bytes()
    symbols, relocations = elf(obj, cwd)
    defined = {s["name"]: s for s in symbols.values() if s["kind"] == "FUNC" and s["section"] != "UND"}
    dwarf = {row["name"]: row for row in dwarf_subprograms(obj, cwd)}
    result = []
    for node in ast(source, flags, cwd):
        if node["kind"] != "FunctionDecl" or not any(ch["kind"] == "CompoundStmt" for ch in node.get("inner", [])):
            continue
        name = node["name"]
        site = node["loc"].get("expansionLoc")
        if not site or site.get("file", str(source)) != str(source) or name not in dwarf or name not in defined:
            continue
        physical = location(site, raw)
        macro = raw[slice(*physical["range"])].decode()
        if macro != "HB_FUNC":
            continue
        debug, symbol = dwarf[name], defined[name]
        debug_path = line_file(obj, cwd, debug["file"])
        assert debug_path == "./" + label or debug_path == label, (debug_path, label)
        assert (debug["line"], debug["address"], debug["size"]) == (physical["line"], symbol["value"], symbol["size"])
        expanded = cpp_rows[physical["line"]]
        assert name in expanded
        calls = []
        for call in nodes(node):
            if call["kind"] != "CallExpr":
                continue
            callee = [n for n in nodes(call["inner"][0]) if n["kind"] == "DeclRefExpr"
                      and n["referencedDecl"]["kind"] == "FunctionDecl"]
            if len(callee) != 1:
                continue
            callee = callee[0]
            loc = callee["range"]["begin"]
            if "offset" not in loc:
                continue
            target = callee["referencedDecl"]["name"]
            pos = location(loc, raw)
            if raw[slice(*pos["range"])] != target.encode():
                continue
            related = [r for r in relocations if r["target"] == symbol["section"] and r["symbol"] == target
                       and symbol["value"] <= r["offset"] < symbol["value"] + symbol["size"]]
            declaration = callee["referencedDecl"]
            calls.append(dict(name=target, site=pos, type=declaration["type"]["qualType"],
                              relocations=related, defined_in_object=defined.get(target)))
        result.append(dict(source=label, source_bytes=channel(raw), invocation=physical, macro=macro,
                           invocation_text=raw.splitlines()[physical["line"] - 1].decode().strip(),
                           expanded=expanded, dwarf=dict(debug, path=label), symbol=symbol, calls=calls))
    return result


def command_labels(command, replacements):
    def label(arg):
        for old_path, new_path in replacements:
            arg = arg.replace(str(old_path), new_path)
        return arg
    return [label(str(arg)) for arg in command]


def link_claim(name, caller, provider, trace, mapping, executable):
    """Corrobore os diagnósticos de --trace-symbol com a contribuição no mapa."""
    uses = [line for line in trace if line.endswith(f": reference to {name}")]
    defs = [line for line in trace if line.endswith(f": definition of {name}")]
    reference = any(line.endswith(f": {caller}: reference to {name}") for line in uses)
    if not reference or len(defs) != 1 or not defs[0].endswith(f": {provider}: definition of {name}"):
        return None
    address, contribution = None, None
    for line in mapping:
        matches = re.fullmatch(r"\s*(?:\.[\w.]+\s+)?(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+)\s*", line)
        if matches:
            contribution = (int(matches[1], 16), int(matches[2], 16), matches[3])
        defined = re.fullmatch(rf"\s*(0x[0-9a-f]+)\s+{re.escape(name)}\s*", line)
        if defined and contribution and contribution[2] == provider:
            start, size, _ = contribution
            value = int(defined[1], 16)
            if start <= value < start + size:
                address = value
                break
    if address is None or not any(s["name"] == name and s["value"] == address and s["section"] != "UND"
                                  for s in executable.values()):
        return None
    return dict(symbol=name, caller=caller, provider=provider, address=address,
                contribution=list(contribution), trace_reference=True, trace_definition=True, map=True)


def dependencies(path):
    return shlex.split(path.read_text().replace("\\\n", "").split(":", 1)[1])
