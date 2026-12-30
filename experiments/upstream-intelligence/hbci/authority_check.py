"""Fail closed on changed inputs. Only a reviewed Git tree can be a baseline."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

TOOL = Path(__file__).resolve().parent
ROOT = TOOL.parents[2]
LOCK = TOOL/'authority-review.json'
DOC = TOOL/'AUTHORITY.md'
HISTORY = TOOL.parent/'80a-80e-authority'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def scan(folder):
    # Include ignored files that could enter the package, in any language.
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if '__pycache__' not in p.parts and p.is_file()}


def compare(expected, actual):
    changed = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
    if changed:
        raise ValueError(f'autoridade requer revisão de produtores e consumidores: {changed}')


def verify():
    lock = str(LOCK.relative_to(ROOT))
    if (git('diff', '--name-only', 'HEAD', '--', lock)
            or git('diff', '--cached', '--name-only', 'HEAD', '--', lock)
            or LOCK.read_bytes() != git('show', 'HEAD:' + lock)):
        raise ValueError('authority-review.json sem commit')
    review = json.loads(LOCK.read_text())
    sha = review['revision']
    if (review['decision'] != 'authority-reviewed' or not review['scope'].strip()
            or git('rev-parse', sha+'^{commit}').decode().strip() != sha
            or git('log','-1','--format=%H',sha,'--',str(DOC)).decode().strip() != sha
            or hashlib.sha256(DOC.read_bytes()).hexdigest() != review['inventory_sha256']):
        raise ValueError('revisão de autoridade ausente ou divergente')
    git('merge-base','--is-ancestor',sha,'HEAD')
    if (git('rev-parse', 'HEAD^').decode().strip() != sha
            or git('diff', '--name-only', sha, 'HEAD').decode().splitlines() != [lock]):
        raise ValueError('commit exclusivo do recibo exigido após revisão')
    rules = json.loads((HISTORY/'rules.json').read_text())
    compare(json.loads((HISTORY/'freeze.json').read_text())['consumers'],
            {k: v['consumers'] for k,v in rules.items()})
    paths = ['--', '.', ':(exclude)MAPA-HARBOUR', ':(exclude)'+str(LOCK.relative_to(ROOT))]
    changes = git('diff','--no-renames','--name-only','-z',sha,*paths)
    changes += git("diff","--cached","--no-renames","--name-only","-z",sha,*paths)
    changes += git('ls-files','-z','--others','--exclude-standard',*paths)
    # Also cover ignored import paths, caches and the external policy.
    changes += git('ls-files', '-z', '--others', '--', str(TOOL), str(TOOL.parent/'76-80-diagnostics'))
    if changes:
        raise ValueError('consumidor ou produtor sem revisão: '+repr(changes.decode().split('\0')[:-1]))
    runtime = TOOL/'hbci_runtime'
    tree = git('ls-tree','-r','-z',sha+':'+str(runtime.relative_to(ROOT)))
    expected = {}
    for rec in tree.split(b'\0')[:-1]:
        meta, path = rec.split(b'\t',1)
        expected[path.decode()] = hashlib.sha256(git('cat-file','blob',meta.split()[2].decode())).hexdigest()
    compare(expected,scan(runtime))
    print('authority-reviewed',sha,len(expected),'runtime files',len(rules),'historical rules')


def controls():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        producer, consumer = folder/'observer.c',folder/'client.prg'
        producer.write_bytes((TOOL/'hbci_runtime/observer.c').read_bytes())
        consumer.write_bytes((TOOL/'hbci_runtime/call-client.prg').read_bytes())
        initial = scan(folder)
        extra = folder/'reader.sql'
        for label, path in [('new',extra),('changed',consumer),('removed',producer)]:
            old = path.read_bytes() if path.exists() else None
            if label == 'removed':
                path.unlink()
            else:
                path.write_bytes((old or b'')+b'-- consumer\n')
            try:
                compare(initial,scan(folder))
            except ValueError as error:
                print(label,error)
            else:
                raise AssertionError(label)
            if old is None:
                path.unlink()
            else:
                path.write_bytes(old)


if __name__ == '__main__':
    verify()
    controls()
