"""Control on the clean hbtest link, without importing the installed projector."""
import json
from pathlib import Path
import struct
import sys


def sections(raw):
    start = struct.unpack_from('<Q',raw,40)[0]
    count, strings = struct.unpack_from('<HH',raw,60)
    headers = [struct.unpack_from('<IIQQQQIIQQ',raw,start+i*64) for i in range(count)]
    index = headers[strings][4]
    for h in headers:
        n = index+h[0]
        yield raw[n:raw.index(0,n)].decode(), h


def contents(path):
    raw = path.read_bytes()
    return {name:(h[1:4],h[5],h[8:],raw[h[4]:h[4]+h[5]] if h[1]!=8 else b'')
            for name,h in sections(raw) if name}


folder = Path(json.loads((Path(sys.argv[1])/'clean.page').read_bytes())['product']['path']).parent
payload, _ = json.loads((folder/'receipt.json').read_bytes())
maps = payload['commands']['observed-link']['mounts']
for item in maps:
    src = Path(item['path']).read_bytes()
    copy = Path(item['copy']).read_bytes()
    assert len(src)==len(copy) and src[:8]==copy[:8]==b'!<arch>\n'
    pos, members, changes = 8, 0, 0
    while pos < len(src):
        begin = pos+60
        end = begin+int(src[pos+48:pos+58])
        assert src[pos:begin]==copy[pos:begin] and src[end:end+end%2]==copy[end:end+end%2]
        if pos==8:
            assert src[begin:end]==copy[begin:end]
        else:
            members+=1
            original = src[begin:end]
            marked = copy[begin:end]
            if original!=marked:
                changes+=1
                table, = [h for n,h in sections(original) if h[1]==2]
                files = [i for i in range(table[4],table[4]+table[5],24) if original[i+4]==4]
                record, = files
                assert original[:record+4]==marked[:record+4] and original[record+24:]==marked[record+24:]
                assert marked[record+4]==0
        pos=end+end%2
    print(json.dumps(dict(library=Path(item['path']).name,bytes=len(src),members=members,marked=changes)))
normal = contents(folder/'baseline')
for name in ('direct','program'):
    actual = contents(folder/name)
    delta = sorted(k for k in normal.keys() | actual.keys() if normal.get(k)!=actual.get(k))
    assert all(not normal[k][0][1]&2 or k=='.note.gnu.build-id' for k in delta)
    print(json.dumps(dict(control='baseline', comparison=name, different_sections=delta,
                          bytes=(folder/name).stat().st_size, normal=(folder/'baseline').stat().st_size)))
