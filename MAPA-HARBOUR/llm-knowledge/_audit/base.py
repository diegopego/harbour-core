"""Dados da revisão fixada. Executar a partir de llm-knowledge."""
import csv
import hashlib
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path as P

rev = '4b1fbdf964b8520ccd3a03d710512e50df682f53'
url = 'https://github.com/harbour/core/blob/' + rev + '/'
with P('../inventario.tsv').open(encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
sha = {r['caminho']: r['git_blob'] for r in rows}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify_bytes(raw, expected):
    header = f'blob {len(raw)}\0'.encode('ascii')
    check(hashlib.sha1(header + raw).hexdigest() == expected, 'blob Git')


@lru_cache(maxsize=256)
def blob(path):
    raw = subprocess.check_output(['git', '-C', '../..', 'cat-file', 'blob', rev + ':' + path])
    verify_bytes(raw, sha[path])
    return raw


def interpret(raw, kind, encoding=None):
    if kind == 'binary':
        check(encoding is None, 'codificação binária')
        return None
    check(kind == 'text' and encoding, 'classificação')
    try:
        return raw.decode(encoding, errors='strict')
    except (UnicodeError, LookupError) as exc:
        raise ValueError('classificação') from exc


def doc(d):
    return d / ('INDEX.md' if d == P('.') else 'README.md')


def save(records):
    P('manifest.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n'
                                            for r in records), encoding='utf-8')
