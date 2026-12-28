"""Git census and review lock. Python AST is used only on Python."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
AREA = LAB.parent.relative_to(ROOT)
BASE = '884e98b2fa134c1094012f6ac0f50d363fd51736'
URL = 'https://github.com/diegopego/harbour-core/blob/'
LOCK = LAB / 'freeze.json'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def scope(path):
    if path.startswith(('hbci/hbci_runtime/', 'hbci/install.py')):
        return 'package'
    if path.startswith('60a-'):
        return 'inactive-B/C'
    if path.startswith('80a-'):
        return 'review'
    if path in ('51-55-calls/client.prg', '76-80-diagnostics/policy.py'):
        return 'external'
    return 'history/test'


def census():
    entries = {}
    tree = git('ls-tree', '-r', '-z', BASE, '--', str(AREA))
    for record in tree.decode().strip('\0').split('\0'):
        meta, full = record.split('\t', 1)
        path = str(Path(full).relative_to(AREA))
        item = dict(scope=scope(path), blob=meta.split()[2], url=URL+BASE+'/'+full)
        if path.endswith('.py'):
            code = ast.parse(git('cat-file', 'blob', item['blob']))
            item['functions'] = {f'{n.name}@{n.lineno}': sum(isinstance(x, (ast.If, ast.IfExp))
                                 for x in ast.walk(n)) for n in ast.walk(code)
                                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            item['imports'] = sorted({x.module or '' for x in ast.walk(code) if isinstance(x, ast.ImportFrom)}
                                     | {a.name for x in ast.walk(code) if isinstance(x, ast.Import) for a in x.names})
        entries[path] = item
    return dict(revision=BASE, files=entries)


def snapshot():
    paths = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', str(AREA))
    entries = {}
    for full in sorted(set(paths.decode().strip('\0').split('\0'))):
        p = ROOT / full
        if not p.exists() or p == LOCK or p.suffix == '.md' or (p.parent == LAB/'results' and p.name != 'universe.json'):
            continue
        entries[str(Path(full).relative_to(AREA))] = hashlib.sha256(p.read_bytes()).hexdigest()
    rules = json.loads((LAB/'rules.json').read_text())
    return dict(files=entries, consumers={k:r['consumers'] for k,r in rules.items()},
                expiry={k:r['until'] for k,r in rules.items() if r['class']=='duplication'})


def verify(expected, actual, stage='80E'):
    for section in ('files', 'consumers', 'expiry'):
        a, b = expected[section], actual[section]
        changed = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
        if changed:
            raise ValueError(f'{section}: {sorted(changed)}')
    if any(end != '80E' or end < stage for end in actual['expiry'].values()):
        raise ValueError('expired')


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':'))+'\n'


if __name__ == '__main__':
    if sys.argv[1:] == ['census']:
        print(dump(census()), end='')
    elif sys.argv[1:] == ['candidate']:
        print(dump(snapshot()), end='')
    else:
        verify(json.loads(LOCK.read_text()), snapshot())
        if census() != json.loads((LAB/'results/universe.json').read_text()):
            raise ValueError('census mismatch')
