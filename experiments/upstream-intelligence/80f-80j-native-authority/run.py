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
    link = [root/'bin/linux/gcc/hbmk2', *[n+'.c' for n in files],area/('on.o' if mode == 'mutant' else mode+'.o'),
                        '-gtcgi','-quiet','-q0','-main=MAIN','-osample','-ldflag=-no-pie','-map','-workdir='+str(work/'obj')]
    p = subprocess.run([*link,'-rebuild'],cwd=work,capture_output=True,text=True)
    assert not p.returncode, p.stderr
    result.update(link_ms=elapsed(start), link_diagnostics=p.stdout+p.stderr,
                  executable_bytes=product.stat().st_size, map=digest(work/'sample.map'))
    cold_hash = digest(product)
    start = perf_counter()
    subprocess.run([*link,'-inc'],cwd=work,capture_output=True,check=True)
    result['incremental_link_ms'] = elapsed(start)
    assert digest(product) == cold_hash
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
            # Retain the original sequence numbers, exercise coverage separately
            # from stream integrity. A changed storage identity must also fail.
            main, = [f for f,info in result['frames'].items() if info[0] == 'MAIN']
            for missing in ('wrong_storage','read','move','write'):
                partial = list(rows)
                for i,(n,frame,tag,args) in enumerate(rows):
                    if frame != main:
                        continue
                    if missing == 'wrong_storage' and tag == 'read':
                        partial[i] = (n,frame,tag,[*args[:-1],'unrelated'])
                        break
                    if tag == missing:
                        del partial[i]
                        break
                try:
                    chain.check(partial,product)
                except ValueError:
                    result['rejected'].append(missing if missing == 'wrong_storage' else 'missing_'+missing)
                else:
                    raise AssertionError(missing)
    return result


manifest = json.loads((area/'core/build.json').read_text())
out = dict(core=manifest['base'], tools=manifest['tools'], reference=manifest['binaries']['reference']['sha256'],
           patch=digest(lab/'native.patch'), sources={p.name:digest(p) for p in work.glob('*.prg')})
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
    assert group['original']['product'] == group['off']['product']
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
