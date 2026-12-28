"""Validação cumulativa do mapa."""
import re
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from _audit.base import blob, check, doc, interpret, rows, sha, url

AUTHORIZED_LOT = 1
COVERAGE = Path('_audit/cobertura.tsv')
LINK = re.compile(r'\[[^\]]+\]\(([^)]+)\)')
PRG = 'utils/hbmk2/hbmk2.prg'
PKG = 'utils/hbmk2/pkg_dynl.hbm'
REQUIRED = {
    PRG: {url + PRG + '#L2928-L2931', url + PRG + '#L6037-L6088'},
    PKG: {url + PKG + '#L8-L10', url + PKG + '#L22-L26', url + PRG + '#L8217-L8229'},
}
EXTERNAL_ENCODINGS = {p: 'utf-8' for p in ('include/hbstdgen.ch', 'config/rules.mk', 'config/globsh.mk')}
BLOCKS = sorted({r['bloco'] for r in rows})


def scope(lot, frontier):
    # PLANO-MAPA, Unidade de trabalho. A autorização é o teto.
    check(1 <= lot <= (len(BLOCKS) + 4) // 5, 'lote')
    allowed = BLOCKS[:5 * lot]
    check(frontier in allowed, 'fronteira')
    completed = set(allowed[:allowed.index(frontier) + 1])
    return {r['caminho'] for r in rows if r['bloco'] in completed}


def identities(data):
    check(len(data) == len(rows), 'quantidade')
    check(len({m['path'] for m in data}) == len(rows), 'duplicação')
    for r, m in zip(rows, data):
        check((m['path'], m['block'], m['blob']) ==
              (r['caminho'], r['bloco'], r['git_blob']), 'identidade')


def content(m, raw):
    text = interpret(raw, m.get('type'), m.get('encoding'))
    if text is None:
        check(m.get('size') == len(raw), 'tamanho')
        return None
    return len(text.splitlines())


def reference(link, records, sizes):
    check(link.startswith(url), 'revisão')
    path, sep, fragment = link[len(url):].partition('#')
    check(path in sha, 'caminho Git')
    if sep:
        match = re.fullmatch(r'L([1-9]\d*)(?:-L([1-9]\d*))?', fragment)
        check(match, 'âncora')
        start, end = map(int, (match[1], match[2] or match[1]))
        if path not in sizes:
            meta = records[path]
            if 'type' not in meta and path in EXTERNAL_ENCODINGS:
                meta = dict(type='text', encoding=EXTERNAL_ENCODINGS[path])
            sizes[path] = content(meta, blob(path))
        check(sizes[path] is not None and start <= end <= sizes[path], 'intervalo')
    return path


def evidence(m, refs, records, sizes):
    path = m['path']
    lines = sizes[path]
    primary = url + path + (f'#L1-L{lines}' if lines is not None else '')
    expected = {primary}
    deps = {}
    for link in refs:
        if link.startswith('https://'):
            name = reference(link, records, sizes)
            if '#' in link:
                expected.add(link)
            if name != path:
                deps[name] = sha[name]
    check(primary in refs and REQUIRED.get(path, set()) <= expected and
          sorted(m['evidence']) == sorted(expected), 'evidência')
    check(m['dependencies'] == deps, 'dependências')


def indexes(docs, assigned):
    direct = defaultdict(set)
    dirs = set()
    for path in assigned:
        p = Path(path)
        direct[p.parent].add(p.name)
        dirs.update(p.parents)
    check({p.parent for p in docs if p.name == 'README.md'} == dirs, 'órfãos')
    entries = {}
    for d in dirs:
        body = docs[doc(d)]
        if d != Path('.'):
            check(d.name + '/README.md' in LINK.findall(docs[doc(d.parent)]), 'subpasta')
        parts = re.split(r'^### (.+)$', body, flags=re.M)
        check(sorted(parts[1::2]) == sorted(direct[d]), 'entradas')
        for name, entry in zip(parts[1::2], parts[2::2]):
            check(re.search(r'[^\W\d_]{3}', LINK.sub('', entry)), 'sem descrição')
            entries[str(d / name)] = LINK.findall(entry)
    return entries, len(dirs)


def validate(data, docs, lot=AUTHORIZED_LOT, extra_docs=()):
    identities(data)
    markers = re.findall(r'^Fronteira concluída — (B\d{3})$', docs[Path('PROGRESS.md')], re.M)
    check(len(markers) == 1, 'declaração')
    assigned = scope(lot, markers[0])
    records = {m['path']: m for m in data}
    observed = {p for p, m in records.items() if m['status'] == 'descrito'}
    check(observed == assigned, 'progresso')
    sizes = {}
    for p, m in records.items():
        if p not in assigned:
            check((m['status'], m['document'], m['review'], m['dependencies'], m['evidence'])
                  == ('pendente', None, None, {}, []), 'pendente')
            continue
        check(m['document'] == str(doc(Path(p).parent)) and
              m['review'] == 'autorrevisado', 'estado')
        sizes[p] = content(m, blob(p))

    entries, count = indexes(docs, assigned)
    local_docs = {p.resolve() for p in set(docs).union(extra_docs)}
    for p, body in docs.items():
        for link in LINK.findall(body):
            if '://' in link:
                reference(link, records, sizes)
            else:
                target = (p.parent / link).resolve()
                check(target.is_relative_to(Path.cwd()) and
                      (target in local_docs or target.is_file() or target == COVERAGE.resolve()), 'link local')
    for p, refs in entries.items():
        evidence(records[p], refs, records, sizes)
    if PRG in assigned:
        flow = docs[Path('utils/hbmk2/_details/hbmk2.prg/fluxo.md')]
        check(REQUIRED[PRG] <= set(LINK.findall(flow)), 'fluxo')
    return observed, count


def publish(observed, output):
    totals = Counter()
    described = Counter()
    dirs = set()
    for path in sha:
        p = Path(path)
        dirs.update(p.parents)
        totals[p.parent] += 1
        described[p.parent] += path in observed
    with NamedTemporaryFile('w', encoding='utf-8', dir=output.parent, delete=False) as tmp:
        print('pasta\tdiretos\tdescritos\tpendentes', file=tmp)
        for d in sorted(dirs):
            print(d, totals[d], described[d], totals[d] - described[d], sep='\t', file=tmp)
    Path(tmp.name).chmod(output.stat().st_mode & 0o777 if output.exists() else 0o644)
    Path(tmp.name).replace(output)
