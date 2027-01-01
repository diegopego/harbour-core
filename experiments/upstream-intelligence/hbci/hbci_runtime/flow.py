"""Fresh single-module projection of the native dead-code traversal."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile
from uuid import uuid4

from build import LAB, sha
import coordinator
import hbmk
import live
from transport import decode, require


def recipe(args, work):
    unit = args.unit.resolve(strict=True)
    root = unit.parent
    inc = args.include.resolve(strict=True)
    if args.hbp:
        desc = args.hbp.resolve(strict=True)
        require(desc.parent == root, "HBP outside unit root")
        cfg = hbmk.profile(root, desc, inc.parent/'bin/linux/gcc/hbmk2', inc, []) | dict(protocol=1)
        seen = hbmk.inspect(cfg)
        plan = coordinator.invoke(work, cfg, seen, plan=True)
        require(str(unit) in plan["planned_units"] and seen == hbmk.inspect(cfg), "unit or plan changed")
        return hbmk.replay(work, unit, plan["compiler_options"], cfg, plan)
    cfg = live.recipe(work, unit, [inc], [], 3, installation=LAB, cwd=root)
    return cfg | dict(captured_options=['-i'+str(inc), '-n1', '-q0', '-w3', '-es2', '-kmo', '-i-', '-gc3'],
                      defines=[], effective_config=[0, 1, 0], protocol=1)


def collect(args, work):
    cfg = recipe(args, work)
    build = json.loads((LAB/'build/build.json').read_bytes())
    require(build["observer_abi"] == 16, "observer ABI")
    products = raw = None
    for i, role in enumerate(("reference", "observed", "observed", "observed")):
        binary = build["binaries"][role]
        require(sha(Path(binary["path"]).read_bytes()) == binary["sha256"], "compiler changed")
        folder = work/str(i)
        folder.mkdir()
        channel = folder/'flow'
        run = uuid4().hex if i >= 2 else None
        env = cfg["environment"] | (dict(HBCI_FLOW=str(channel)) if run else {})
        proc, files, _, _ = live.invoke(cfg | dict(environment=env), binary["path"],
                                        folder/'out', run, folder/'events')
        require(proc.returncode == 0 and {'.c', '.ppo', '.ppt'} <= {Path(n).suffix for n in files},
                "compiler or products missing")
        require(products is None or products == files, "compiler products differ")
        products = files
        if run:
            facts = decode((folder/'events').read_bytes(), run, cfg, 0)
            require(live.freshness(cfg, facts['dependencies'], facts['evidence'])[0] == 'atual',
                    "dependency changed")
            current = (channel.read_bytes(), facts['dependencies'], facts['evidence']['attempts'])
            require(raw is None or raw == current, "different native replay")
            raw = current
    events, deps, misses = raw
    generation = live.digest(["flow/1", args.profile, cfg, build["observer_abi"], sha(events),
                              deps, misses, {k: sha(v) for k, v in products.items()}])
    return events, generation, cfg, facts


def read_graphs(events):
    """F1 phases are independent. A is a queue request, N the direct request."""
    require(events.endswith(b'Z\n'), "flow footer")
    graphs = []
    for section in events.decode('utf-8').split('\nZ\n')[:-1]:
        header, *records = section.splitlines()
        version, phase, length, block, module, line, name = header.split(' ', 6)
        require(version == 'F1' and phase == str(1+len(graphs)%2), "flow phase")
        nodes = {}
        size = int(length)
        graph = dict(scope=len(graphs)//2, name=name, block=block=='1', module=module=='1',
                     compiler_line=int(line), size=size, nodes=nodes)
        graphs.append(graph)
        if size < 2:
            require(not records, "short traversal")
            continue
        require(records and records.pop() == 'D', 'unfinished traversal '+header)
        for record in records:
            kind, *data = record.split()
            if kind == 'N':
                pc, code, marker = map(int, data[:3])
                origin = None if data[3] == "-" else bytes.fromhex(data[3]).decode()
                require(0 <= pc < size and pc not in nodes, "invalid point")
                node = nodes[pc] = dict(pc=pc, code=code, pp_module=origin, line=marker or None,
                                        terminal=False, boundary=False, requests=[])
            elif record in ('T','X'):
                node['terminal' if record == 'T' else 'boundary'] = True
            else:
                handler, request, destination = data
                require(kind == 'E' and request in ('A','N'), "flow request")
                node['requests'].append(dict(handler=handler, request=request, target=int(destination)))
        require(0 in nodes, "missing entry")
        for node in nodes.values():
            edges = node['requests']
            require(edges and edges[-1]['request']=='N' and
                    all(e['request']=='A' for e in edges[:-1]) and
                    all(e['target'] in nodes for e in edges if e['target'] != size) and
                    (not node['terminal'] or (len(edges)==1 and edges[0]['target']==size)),
                    "missing native successor")
    require(graphs and len(graphs)%2 == 0, "empty or unpaired flow")
    return graphs


def blocks(graph, generation):
    nodes = graph['nodes']
    incoming = defaultdict(list)
    starts = {0}
    for pc, node in nodes.items():
        if node['line'] or node['boundary']:
            starts.add(pc)
        edges = node['requests']
        for edge in edges:
            t = edge['target']
            if t in nodes:
                incoming[t].append(pc)
                if len(edges)>1 or node['boundary']:
                    starts.add(t)
    starts.update(pc for pc in nodes if len(incoming[pc]) != 1)
    def identity(pc):
        return live.digest([generation, graph["scope"], pc])[:32]
    result = {}
    for start in sorted(starts & nodes.keys()):
        chain = []
        pc = start
        while True:
            node = nodes[pc]
            chain.append(node)
            edges = node['requests']
            if len(edges)!=1 or edges[0]['target'] in starts or edges[0]['target'] not in nodes:
                break
            pc = edges[0]['target']
        result[start] = dict(id=identity(start), pp_module=nodes[start]["pp_module"], line=nodes[start]['line'], start=start, end=pc,
                             terminal=node['terminal'], boundary=node['boundary'],
                             points=chain, successors=[], predecessors=[])
    require(sum(len(b['points']) for b in result.values()) == len(nodes), "block coverage")
    for b in result.values():
        if b['boundary']:
            continue
        for ordinal, edge in enumerate(b['points'][-1]['requests']):
            if edge['target'] in nodes:
                target = result[edge['target']]
                proof = dict(pc=b['end'], ordinal=ordinal, **edge)
                b['successors'].append(dict(id=target['id'], line=target['line'], **proof))
                target['predecessors'].append(dict(id=b['id'], line=b['line'], **proof))
    return list(result.values())


def query(args):
    with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
        events, gen, cfg, facts = collect(args, Path(tmp))
    graphs = read_graphs(events)
    rows, census = [], []
    for g, later in zip(graphs[::2], graphs[1::2]):
        bs = blocks(g, gen)
        summary = {k:v for k,v in g.items() if k!='nodes'}
        summary.update(scope=live.digest([gen, g['scope']])[:32], visits=len(g['nodes']), later_visits=len(later['nodes']),
                       decisions=sum(len(b['successors'])>1 for b in bs),
                       edges=sum(len(b['successors']) for b in bs),
                       entry=bs[0]['id'] if bs else None, exits=[b['id'] for b in bs if b['terminal']],
                       boundaries=[b['id'] for b in bs if b['boundary']])
        census.append(summary)
        selected = [b for b in bs if args.all or b['id']==args.id or
                    (args.at and b['line']==args.at)]
        if selected and args.ancestors:
            index = {b['id']:b for b in bs}
            seen = {b['id'] for b in selected}
            for b in selected:
                for edge in b['predecessors']:
                    if edge['id'] not in seen:
                        seen.add(edge['id'])
                        selected.append(index[edge['id']])
        if selected:
            for b in selected:
                if not args.details:
                    del b['points']
            rows.append(dict(**summary, blocks=selected))
    require(not args.id or rows, "unknown block or stale generation")
    page = dict(schema="hbci.flow", version=1, generation=gen, unit=cfg["unit"], profile=args.profile,
                origin=cfg["origin"], phase="before-OptimizePCode", coverage="partial",
                execution="not-observed", feasibility=None, coordinates="compiler-line", authority="hbdead/F1",
                gaps=["physical column", "prior reductions", "exceptional transfers", "call effects"],
                first_missing=("line-marker" if not rows else "sequence" if any(r["boundaries"] for r in rows)
                               else "path-feasibility"), rows=rows)
    if args.details:
        page.update(census=census, options=cfg['captured_options'], dependencies=[
            d['path'] for d in facts['dependencies']], config=facts['evidence']['config'])
    return page


def main(argv):
    parser = argparse.ArgumentParser(prog='hbci flow')
    parser.add_argument('unit', type=Path)
    parser.add_argument('--include', required=True, type=Path)
    parser.add_argument('--hbp', type=Path)
    parser.add_argument('--profile', default='default')
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument('--at', type=int)
    selector.add_argument('--id')
    selector.add_argument('--all', action='store_true')
    parser.add_argument('--ancestors', action='store_true', help='Include structural predecessors recursively')
    parser.add_argument('--details', action='store_true')
    print(json.dumps(query(parser.parse_args(argv)), separators=(',',':')))
    return 0
