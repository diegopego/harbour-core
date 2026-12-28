"""Execute em llm-knowledge com python3 -B validar.py."""
import json
import subprocess
from pathlib import Path

from _audit.base import rows
from _audit.controle import COVERAGE, publish, validate
from _audit.testes import tests


def run(data, docs, output):
    observed, count = validate(data, docs)
    tests(data, docs, run)
    publish(observed, output)
    print('OK', len(observed), 'descritos,', len(rows) - len(observed), 'pendentes,',
          count, 'índices')


if __name__ == '__main__':
    subprocess.run(['python3', '../verificar.py', '../..'], check=True)
    with Path('manifest.jsonl').open(encoding='utf-8') as f:
        data = list(map(json.loads, f))
    docs = {p: p.read_text(encoding='utf-8') for p in Path('.').rglob('*.md')}
    run(data, docs, COVERAGE)
