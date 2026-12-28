"""Regressões em memória. Nenhuma promoção no manifesto ou no índice real."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from _audit import controle as v
from _audit.base import blob, check, doc, rows, sha, url, verify_bytes


def rejects(reason, action):
    try:
        action()
    except ValueError as exc:
        if str(exc) != reason:
            raise
    else:
        raise AssertionError('aceitação indevida: ' + reason)


def samples():
    binaries = json.loads(Path('_audit/binarios.json').read_text(encoding='utf-8'))
    expected = set()
    for block, prefix, count in [('B006', 'config/dos', 4), ('B008', 'config/os2', 3)]:
        paths = {r['caminho'] for r in rows if r['bloco'] == block and
                 r['caminho'].startswith(prefix) and r['caminho'].endswith('.exe')}
        check(len(paths) == count, 'bloco binário')
        expected.update(paths)
    check(len(binaries) == len(expected) == 7 and
          {m['path'] for m in binaries} == expected, 'amostra')
    for m in binaries:
        p = m['path']
        check(m['blob'] == sha[p] and m['type'] == 'binary', 'amostra binária')
        raw = blob(p)
        check(raw.startswith(b'MZ'), 'assinatura')
        if p.startswith('config/os2'):
            offset = int.from_bytes(raw[60:64], 'little')
            check(raw[offset:offset+2] == b'LX', 'assinatura LX')
        sizes = {p: v.content(m, raw)}
        v.evidence(dict(m, dependencies={}), [url + p], {p: m}, sizes)
        rejects('intervalo', lambda: v.reference(url + p + '#L1', {p: m}, sizes))
    raw = 'ação\nfim'.encode('iso-8859-1')
    check(v.content(dict(type='text', encoding='iso-8859-1'), raw) == 2, 'Latin-1')
    rejects('classificação', lambda: v.content(dict(type='text', encoding='utf-8'), raw))
    rejects('blob Git', lambda: verify_bytes(raw, '0' * 40))
    print('OK 7 binários, Latin-1, rejeição de linhas binárias, UTF-8 inválido e bytes divergentes')
    return {m['path']: m for m in binaries}


def regression(data, docs):
    # Projeta B001–B005 mesmo se o índice de config ganhar outras seções.
    first = v.scope(1, 'B005')
    check(len(first) == 66, 'lote 01')
    records = []
    folders = {d for p in first for d in Path(p).parents}
    subset = {p: body for p, body in docs.items()
              if p.name != 'README.md' or p.parent in folders}
    for d in folders:
        parts = re.split(r'(?=^### )', docs[doc(d)], flags=re.M)
        subset[doc(d)] = parts[0] + ''.join(
            s for s in parts[1:] if str(d / s.splitlines()[0][4:]) in first)
    for m in data:
        if m['path'] in first:
            records.append(m.copy())
        else:
            records.append(dict(m, status='pendente', document=None, review=None,
                                evidence=[], dependencies={}))
    subset[Path('PROGRESS.md')] = 'Fronteira concluída — B005'
    observed, count = v.validate(records, subset, lot=1, extra_docs=docs)
    check(observed == first and count == 17, 'regressão')
    return records, subset


def future(data, docs, binaries):
    check([sum(r['bloco'] == f'B{i:03}' for r in rows) for i in range(6, 11)]
          == [25, 25, 25, 25, 8], 'blocos futuros')
    first = v.scope(1, 'B005')
    second = v.scope(2, 'B010') - first
    docs[Path('PROGRESS.md')] = 'Fronteira concluída — B010'
    for m in data:
        path = m['path']
        if path not in second:
            continue
        p = Path(path)
        dest = doc(p.parent)
        if dest not in docs:
            docs[doc(p.parent.parent)] += f'\n[teste]({p.parent.name}/README.md)\n'
            docs[dest] = '# Simulação\n'
        if path in binaries:
            m.pop('encoding', None)
            m.update(binaries[path])
        else:
            m.update(type='text', encoding='iso-8859-1', evidence=[url + path + '#L1-L256'])
        link = m['evidence'][0]
        docs[dest] += f'\n### {p.name}\n\nAmostra sintética. [teste]({link})\n'
        m.update(document=str(dest), status='descrito', review='autorrevisado')

    def simulated(path):
        if path in second and path not in binaries:
            # Espaço para as âncoras externas já presentes no mapa.
            return 'ação\n'.encode('iso-8859-1') * 256
        return blob(path)

    with patch.object(v, 'blob', simulated):
        rejects('fronteira', lambda: v.validate(data, docs, lot=1))
        observed, _ = v.validate(data, docs, lot=2)
        check((len(observed), len(data) - len(observed)) == (174, 3666), 'simulação')
        regression(data, docs)
    print('OK simulação isolada B010 com 174/3666 e regressão B005 com 66/3774')


def tests(data, docs, run):
    binaries = samples()
    records, subset = regression(data, docs)
    target = Path('utils/hbmk2/README.md')
    primary = records[0]['evidence'][0]
    pkg = next(i for i, m in enumerate(records) if m['path'] == v.PKG)
    anchor = primary.split('#')[0] + '#L2'
    sample = dict(records[0], evidence=[*records[0]['evidence'], anchor])
    refs = v.LINK.findall(subset[target].split('### Makefile\n')[1].split('\n### ')[0])
    v.evidence(sample, refs + [anchor], {}, {sample['path']: 35})
    cases = [
        ('quantidade', lambda a, d: a.pop()),
        ('duplicação', lambda a, d: a.__setitem__(1, a[0])),
        ('identidade', lambda a, d: a[0].update(blob='0' * 40)),
        ('evidência', lambda a, d: a[0].update(evidence=[])),
        ('evidência', lambda a, d: a[pkg].update(evidence=a[pkg]['evidence'][:-1])),
        ('dependências', lambda a, d: a[0].update(dependencies={})),
        ('sem descrição', lambda a, d: d.update({target: re.sub(
            r'(?s)(### Makefile\n).*?(?=\[Fonte)', r'\1', d[target], count=1)})),
        ('link local', lambda a, d: d.update({target: d[target] + '[x](inexistente.md)'})),
        ('progresso', lambda a, d: a[66].update(status='descrito')),
        ('fronteira', lambda a, d: d.update({Path('PROGRESS.md'): 'Fronteira concluída — B006'})),
    ]
    for fragment, reason in [('#L35-L1', 'intervalo'), ('#L1-L999999', 'intervalo'),
                             ('#L0', 'âncora'), ('', 'revisão')]:
        bad = primary.split('#')[0] + fragment if fragment else primary.replace(url, url[:-3] + 'xx/')
        cases.append((reason, lambda a, d, bad=bad: d.update({target: d[target].replace(primary, bad)})))
    for reason, mutate in cases:
        a, d = [m.copy() for m in records], subset.copy()
        mutate(a, d)
        rejects(reason, lambda: v.validate(a, d, lot=1))
    with TemporaryDirectory() as tmp:
        output = Path(tmp) / 'cobertura.tsv'
        output.write_bytes(b'anterior')
        rejects('quantidade', lambda: run(data[:-1], docs, output))
        check(output.read_bytes() == b'anterior', 'publicação')
    print('OK', len(cases), 'mutações por motivo esperado e cobertura preservada')
    future(records, subset, binaries)
