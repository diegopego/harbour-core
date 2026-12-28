"""Negative controls in a disposable installation, never in the Core."""
import json
from pathlib import Path
import subprocess
import sys

area, prefix = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[3]
installed = (prefix/'lib/hbci/current').resolve()
sys.path.insert(0, str(installed))
import authority
import build
import diagnostics

assert not hasattr(diagnostics, 'MACROS')
assert not any((installed/f'{name}.py').exists() for name in ('value_flow','effects','rename'))
assert next(diagnostics.boundaries({}))[0] == 'coverage.instrumentation'
assert next(diagnostics.boundaries({'transport':9}))[0] == 'coverage.instrumentation'
assert authority.selector('sTr') == 'STR'
assert authority.selector('a'*63) == 'A'*63
try:
    authority.selector('a'*64)
except ValueError:
    pass
else:
    raise AssertionError('silent truncation')
area.mkdir()
headers = area/'include'
headers.mkdir()
for file in (root/'include').iterdir():
    if file.name != 'hbpcode.h':
        (headers/file.name).symlink_to(file)
source = (root/'include/hbpcode.h').read_text()
header = headers/'hbpcode.h'
header.write_text(source.replace('HB_P_AND = 0,','HB_P_MACROFIXTURE = 0,\n   HB_P_AND,'))
changed = build.constants(area, headers)
native = authority.load()[1]
assert changed['HB_P_MACROPUSH'] == native['HB_P_MACROPUSH']+1
assert changed['HB_P_MACROFIXTURE'] == 0
header.write_text(source.replace('HB_P_AND = 0,','HB_P_AND = 1,'))
try:
    build.constants(area, headers)
except ValueError:
    pass
else:
    raise AssertionError('incomplete enum')
manifest = installed/'build/build.json'
old = manifest.read_bytes()
cmd = [sys.executable, '-B', '-c', 'import authority; authority.load()']
for field in ('base','observer_abi','constants','authority_sha256'):
    data = json.loads(old)
    data[field] = {} if field == 'constants' else 'wrong'
    try:
        manifest.write_text(json.dumps(data))
        result = subprocess.run(cmd, cwd=installed, capture_output=True)
        assert result.returncode and b'incompat' in result.stderr
    finally:
        manifest.write_bytes(old)
subprocess.run(cmd, cwd=installed, check=True)
print(json.dumps(dict(original=native['HB_P_MACROPUSH'], shifted=changed['HB_P_MACROPUSH'],
                      rejected=['incomplete enum','base','observer_abi','constants','authority_sha256','truncation'],
                      missing='coverage.instrumentation', old_modules_present=False)))
