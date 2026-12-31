"""elfutils libelf.so.1 GElf ABI, little endian x86-64 REL/PIE only."""
import ctypes as c
import struct
from hashlib import sha256

lib = c.CDLL("libelf.so.1")
ptr, size, integer = c.c_void_p, c.c_size_t, c.c_int


def api(name, result, *args):
    f = getattr(lib, name)
    f.restype, f.argtypes = result, args
    return f


version = api("elf_version", integer, integer)
begin = api("elf_begin", ptr, integer, integer, ptr)
end = api("elf_end", integer, ptr)
section = api("elf_getscn", ptr, ptr, size)
header = api("gelf_getshdr", ptr, ptr, ptr)
data = api("elf_getdata", ptr, ptr, ptr)
string = api("elf_strptr", c.c_char_p, ptr, size, size)
sym = api("gelf_getsym", ptr, ptr, integer, ptr)
rela = api("gelf_getrela", ptr, ptr, integer, ptr)


def check(ok):
    if not ok:
        raise ValueError("ELF64 incompatível")


def read(path, kind):
    raw = path.read_bytes()
    check(version(1) and raw[:7] == b'\x7fELF\x02\x01\x01' and len(raw) >= 64)
    check(struct.unpack_from('<HHI', raw, 16) == (kind, 62, 1))
    count, names = struct.unpack_from('<HH', raw, 60)
    check(0 < names < count)
    with path.open('rb') as f:
        e = begin(f.fileno(), 1, None)
        check(e)
        try:
            return project(e, raw, count, names)
        finally:
            end(e)


def project(e, raw, count, names):
    sections, symbols, relocations, allocated = [], [], {}, {}
    buf = c.create_string_buffer(64)

    def label(index, offset):
        entry = string(e, index, offset)
        check(entry is not None)
        return entry.decode()

    for i in range(count):
        s = section(e, i)
        check(s and header(s, buf))
        n, t, flags, addr, pos, length, link, info, _, stride = struct.unpack('<IIQQQQIIQQ', buf.raw)
        name = label(names, n) if n else ''
        sections.append((name, t, s, length, stride, link, info))
        if flags & 2 and name != '.note.gnu.build-id':
            check(name not in allocated and (t == 8 or pos + length <= len(raw)))
            content = b'' if t == 8 else raw[pos:pos+length]
            allocated[name] = (addr, flags, length, sha256(content).hexdigest())
    tables = [i for i, row in enumerate(sections) if row[1] == 2]
    check(len(tables) == 1)
    for name, t, s, length, stride, link, info in sections:
        if t not in (2, 4):
            continue
        d = data(s, None)
        check(d and stride == 24 and length % stride == 0)
        check(t != 4 or info < count)
        for i in range(length // stride):
            if t == 2:
                check(sym(d, i, buf))
                n, tag, other, idx, value, width = struct.unpack_from('<IBBHQQ', buf)
                symbols.append(dict(name=label(link, n), bind=tag >> 4, type=tag & 15,
                                    section=sections[idx][0] if 0 < idx < count else None,
                                    index=idx, value=value, size=width, other=other))
            else:
                check(rela(d, i, buf))
                off, tag, add = struct.unpack_from('<QQq', buf)
                key = (sections[info][0], off)
                check(key not in relocations)
                relocations[key] = dict(offset=off, kind=tag & 0xffffffff, addend=add,
                                        symbol=tag >> 32, static=link == tables[0])
    return symbols, relocations, allocated
