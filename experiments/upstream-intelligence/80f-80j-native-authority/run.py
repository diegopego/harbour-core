"""Build identical private recipes in one workspace, one job."""
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter

from observe import digest, observe
import chain

lab = Path(__file__).resolve().parent
root = lab.parents[2]
area = Path(sys.argv[1]).resolve()
work = area/'recipe'
work.mkdir(exist_ok=True)
sources = ['main','middle','leaf','exercise']
for name in sources+['classes']:
    (work/(name+'.prg')).write_bytes((lab/(name+'.prg')).read_bytes())
(work/'single.prg').write_bytes(b'\n'.join((work/(n+'.prg')).read_bytes() for n in sources))


def elapsed(start):
    return round(1000*(perf_counter()-start),3)


def compile_c(mode, files, gc):
    start = perf_counter()
    diagnostics, events, hashes = [], [], {}
    for name in files:
        p = subprocess.run([area/mode, name+'.prg','-n','-q0','-gc'+str(gc),'-i'+str(root/'include')],
                           cwd=work, capture_output=True, text=True)
        diagnostics.append(p.stdout)
        for line in p.stderr.splitlines():
            (events if line.startswith('12C ') else diagnostics).append(line)
        assert not p.returncode, diagnostics
        hashes[name] = digest(work/(name+'.c'))
    return dict(c=hashes, diagnostics=diagnostics, compiler_events=events, compile_ms=elapsed(start))


def trial(mode, files, gc):
    result = compile_c(mode, files, gc)
    product = work/'sample'
    start = perf_counter()
    p = subprocess.run([root/'bin/linux/gcc/hbmk2', *[n+'.c' for n in files],area/('on.o' if mode == 'mutant' else mode+'.o'),
                        '-gtcgi','-quiet','-q0','-main=MAIN','-osample','-ldflag=-no-pie','-map'],
                       cwd=work, capture_output=True, text=True)
    assert not p.returncode, p.stderr
    result.update(link_ms=elapsed(start), link_diagnostics=p.stdout+p.stderr,
                  executable_bytes=product.stat().st_size, map=digest(work/'sample.map'))
    subprocess.run(["objcopy","--strip-debug",product,work/"stripped"],check=True)
    result["stripped"] = digest(work/"stripped")
    start = perf_counter()
    meta, rows = observe(product, mode in ('on','mutant'))
    result.update(meta, isolated_ms=elapsed(start))
    if files == ['classes']:
        assert meta['stdout'].split() == ['5','6','99']
        if rows:
            result['installed'] = [[n,f,*a[:3],a[4]] for n,f,k,a in rows
                                   if k == 'installed' and a[1] in ('PARENT','CHILD','MIDDLE')]
            assert [r[3:] for r in result['installed'] if r[4] == 'Result'] == [
                ['PARENT','Result','__msgEvalInline'], ['CHILD','Result','CHILD_RESULT']]
    else:
        assert meta['stdout'].split() == '1 2 22 2 9 0 3 3 4 3 9caught 17'.split()
        if rows and gc == 0:
            result.update(chain.check(rows,product))
            for missing in ('read','move','write'):
                partial = [r for r in rows if r[2] != missing]
                try:
                    chain.check(partial,product)
                except (ValueError,IndexError,AssertionError):
                    continue
                raise AssertionError(missing)
    return result


out = dict(patch=digest(lab/'native.patch'), sources={p.name:digest(p) for p in work.glob('*.prg')})
modes = ['original','off','on']
out['build'] = {m:[digest(area/m),digest(area/(m+'.o'))] for m in modes}
assert out["build"]["original"] == out["build"]["off"]
for key, files, gc in [('split',sources,0), ('single',['single'],0), ('realC',sources,3),
                       ('classes',['classes'],0)]:
    group = out[key] = {}
    for mode in modes:
        print(key, mode, file=sys.stderr)
        group[mode] = trial(mode,files,gc)
    for field in ['c','diagnostics','link_diagnostics','stdout']:
        assert group['original'][field] == group['off'][field] == group['on'][field], field
    ref = compile_c('core/reference/harbour',files,gc)
    assert ref['c'] == group['original']['c'] and ref['diagnostics'] == group['original']['diagnostics']
    assert group['original']['stripped'] == group['off']['stripped']
    assert group['on']['compiler_events'] and not group['off']['compiler_events']
mutant = out['mutant'] = trial('mutant',sources,0)
original = out['split']['on']
assert mutant['stdout'] == original['stdout']
assert mutant['c']['main'] != original['c']['main']
assert any('rewrite CALLERTWO ' in e for e in original['compiler_events'])
assert not any('rewrite ' in e for e in mutant['compiler_events'])
assert mutant['events'] != original['events']
out['mutant_compiler'] = digest(area/'mutant')
out['rss_kib'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
print(json.dumps(out,indent=1))
