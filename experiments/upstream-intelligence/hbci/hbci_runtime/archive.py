"""GNU ar32, short names, native ELF64 objects. Never rebuild the index."""
from hashlib import sha256
import re
import struct

import elf64
from transport import require


def sha(raw):
    return sha256(raw).hexdigest()


def members(raw):
    require(raw.startswith(b"!<arch>\n"), "archive comum GNU necessário")
    pos = 8
    offsets = set()
    while pos < len(raw):
        head = raw[pos:pos+60]
        length = head[48:58].rstrip()
        require(head[58:] == b"`\n" and length.isdigit(), "cabeçalho ar inválido")
        start = pos + 60
        end = start + int(length)
        require(end <= len(raw) and (not end % 2 or raw[end:end+1] == b"\n"), "membro truncado")
        name = head[:16].rstrip()
        if pos == 8:
            require(name == b"/" and end >= start+4, "índice GNU32 ausente")
            count = int.from_bytes(raw[start:start+4], "big")
            stop = start+4+4*count
            require(count and stop < end and raw[stop:end].count(0) in (count, count+1)
                    and raw[end-1] == 0, "índice truncado")
            index = set(struct.unpack_from(f">{count}I", raw, start+4))
        else:
            require(re.fullmatch(rb"[a-zA-Z0-9_.+-]+/", name), "nome ar fora do recorte")
            offsets.add(pos)
            yield pos, name[:-1].decode(), raw[start:end]
        pos = end + end % 2
    require(offsets and index <= offsets, "offset de índice inválido")


def instrument(path, copy, work):
    raw = path.read_bytes()
    marked = bytearray(raw)
    identity = dict(path=str(path), sha256=sha(raw), copy=str(copy), bytes=len(raw))
    rows = []
    for offset, name, obj in members(raw):
        work.write_bytes(obj)
        symbols, rels, alloc = elf64.read(work, 1)
        files = [i for i, s in enumerate(symbols) if s["type"] == 4]
        if len(files) != 1 or ".text" not in alloc or not alloc[".text"][2]:
            continue
        i, = files
        file = symbols[i]
        if (file["bind"] or file["index"] != 0xfff1 or file["other"] or file["value"]
                or file["size"] or any(r["symbol"] == i for r in rels.values())):
            continue
        # Preserve every index and string. Only replace the local FILE record.
        sh = struct.unpack_from("<Q", obj, 40)[0]
        stride, count = struct.unpack_from("<HH", obj, 58)
        require(stride == 64 and sh+64*count <= len(obj), "seções inválidas")
        headers = [struct.unpack_from("<IIQQQQIIQQ", obj, sh+64*j) for j in range(count)]
        table, = [h for h in headers if h[1] == 2]
        text = next((s["index"] for s in symbols if s["section"] == ".text"), None)
        if not text or headers[text][1:3] != (1, 6) or any(h[1] in (9, 17) for h in headers):
            continue
        begin = table[4]+24*i
        require(i < table[7] and not table[2] and 64 <= begin < begin+24 <= sh
                and all(h == table or h[1] == 8 or h[4]+h[5] <= begin or h[4] >= begin+24
                        for h in headers), "registro local sobreposto")
        tag = int(sha(f"{path}:{identity['sha256']}:{offset}".encode())[:15], 16) | (1 << 60)
        patched = obj[:begin+4] + struct.pack("<BBHQQ", 0, 0, text, 0, tag) + obj[begin+24:]
        work.write_bytes(patched)
        after, refs, sections = elf64.read(work, 1)
        expected = dict(file, type=0, index=text, section=".text", size=tag)
        require(after == symbols[:i]+[expected]+symbols[i+1:] and refs == rels and alloc == sections,
                "intervenção alterou o membro")
        marked[offset+60:offset+60+len(obj)] = patched
        definitions = [s for s in symbols if s["index"] == text and s["type"] == 2 and s["size"]
                       and s["bind"] in (1, 2) and s["value"]+s["size"] <= alloc[".text"][2]]
        aliases = [s["value"] for s in definitions
                   if sum(t["index"] == text and t["value"] == s["value"] and t["type"] == 2
                          for t in symbols) != 1]
        rows.append(dict(aliases=aliases, name=name, offset=offset, sha256=sha(obj), marked=sha(patched),
                         tag=tag, file=file["name"], definitions=definitions))
    work.unlink()
    copy.write_bytes(marked)
    return dict(identity, marked=sha(marked)), rows


def resolve(archives, final, baseline):
    result = {}
    tags = set()
    prior_sizes = {s["size"] for s in baseline}
    by_size = {}
    for symbol in final:
        by_size.setdefault(symbol["size"], []).append(symbol)
    for archive, rows in archives:
        for row in rows:
            tag = row["tag"]
            require(tag not in tags and tag not in prior_sizes, "colisão de marca")
            tags.add(tag)
            marks = by_size.get(tag, [])
            require(len(marks) <= 1, "marca ambígua")
            anchor = marks[0] if marks else None
            if anchor:
                require(anchor["name"] == row["file"] and anchor["section"] == ".text"
                        and not (anchor["type"] or anchor["bind"] or anchor["other"]), "marca inválida")
            member = {k: v for k, v in row.items() if k not in ("definitions", "aliases")}
            for sym in row["definitions"]:
                result.setdefault(sym["name"], []).append(dict(archive=archive, member=member,
                    extracted=True if anchor else None, anchor=anchor, definition=sym,
                    alias=sym["value"] in row["aliases"]))
    return result


def join(units, candidates):
    for unit in units.values():
        for slot in unit["slots"].values():
            entry = slot["entry"]
            dst = entry.get("final")
            options = candidates.get((entry["elf_symbol"] or {}).get("name"), [])
            slot["archive_candidates"] = options
            if not dst or dst["other"] or slot["selection"]:
                continue
            matches = []
            for option in options:
                sym, anchor = option["definition"], option["anchor"]
                if (anchor and not option["alias"] and sym["bind"] == 1 and not sym["other"]
                        and sym["size"] == dst["size"] and sym["name"] == dst["name"]
                        and anchor["value"] + sym["value"] == dst["value"]):
                    matches.append(dict(option, symbol=dst["name"], address=dst["value"], kind="archive"))
            if len(matches) == 1:
                slot["selection"], = matches
