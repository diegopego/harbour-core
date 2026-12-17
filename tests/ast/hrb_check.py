"""Normalize only routine-table names in HRB v2 (see src/compiler/genhrb.c)."""


def normalized(data, old, new):
    if data[:6] != b"\xc0HRB\x02\x00":
        raise ValueError("unsupported HRB")
    offset = 6

    def take(n):
        nonlocal offset
        offset += n
        if offset > len(data):
            raise ValueError("truncated HRB")
        return data[offset - n:offset]

    def count():
        return int.from_bytes(take(4), "little")

    def name():
        return take(data.index(b"\0", offset) + 1 - offset)[:-1]

    symbols, functions = [], []
    for _ in range(count()):
        label, flags = name(), take(2)
        # SYM_FUNC and SYM_EXTERN only. Do not rewrite message names.
        if label == old and flags[1] in (1, 2) and not flags[0] & 0x20:
            label = new
        symbols.append((label, flags))
    for _ in range(count()):
        label = name()
        functions.append((new if label == old else label, take(count())))
    if offset != len(data):
        raise ValueError("unexpected trailing bytes")
    return symbols, functions
