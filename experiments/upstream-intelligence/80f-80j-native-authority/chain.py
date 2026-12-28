"""Assertions for these fixtures only. Never identify values by equality."""
import subprocess


def check(rows, product):
    nm = subprocess.check_output(['nm', '--defined-only', product], text=True)
    symbols = {name:int(addr,16) for addr, kind, name in
               (line.split() for line in nm.splitlines() if len(line.split()) == 3)
               if kind == 'T'}
    frames = {f:a for _, f, tag, a in rows if tag == 'enter'}
    def calls(name):
        matches = [f for f,a in frames.items() if a[4] == name]
        for f in matches:
            assert int(frames[f][5],16) == symbols['HB_FUN_'+name]
        return matches

    def events(f, tag):
        return [a for _, owner, kind, a in rows if owner == f and kind == tag]

    def require(condition):
        if not condition:
            raise ValueError('missing item or frame evidence')

    main, = calls('MAIN')
    second, = calls('CALLERTWO')
    middle, = [f for f in calls('MYFUNC') if frames[f][0] == main]
    other, = [f for f in calls('MYFUNC') if frames[f][0] == second]
    leaf, = [f for f in calls('MYFUNC1') if frames[f][0] == middle]
    alt, = [f for f in calls('MYFUNC1') if frames[f][0] == main]
    assert not calls('UNSEEN') and not events(alt,'plus') and events(alt,'move')
    assert [frames[f][3] for f in calls('COUNTARGS')] == ['0','3','3']
    bad, = calls('BAD')
    blocks = [f for f,a in frames.items() if a[4] == 'EVAL']
    assert any(events(f,'plus') for f in blocks)
    assert any(frames[f][0] == bad for f in blocks)
    assert not events(bad,'plus') and any(a[2] != '0' for a in events(bad,'after'))
    for f in calls('CHANGE'):
        a,b = events(f,'read')
        x,y = events(f,'write')
        require(a[1] != b[1] and a[2] == b[2] == x[1] == y[1])
    assert len(calls('CHANGE')) == 2

    def assignment(f, index):
        local, = [a for a in events(f,'local') if a[0] == index]
        matches = [a for a in events(f,'write') if a[:2] == local[1:]]
        require(len(matches) == 1)
        return matches[0]

    b, coincident = assignment(main,'1'), assignment(main,'3')
    assert b[1] != coincident[1] and b[2] == coincident[2] == '1'
    def passage(caller, callee, index, storage):
        require(frames[callee][0] == caller and frames[callee][3] == '1')
        reads = [a for a in events(caller,'read') if a[0] == index and a[1] == a[2] == storage]
        args = {a[0] for a in events(callee,'slot')}
        targets = {a[1] for a in events(callee,'read')}
        # Storage matches alone can recur after a pop. Require a direct
        # enclosing operation and a single copy at the tested source line.
        entry, = [n for n,f,k,_ in rows if f == callee and k == 'enter']
        prior = [(n,a) for n,f,k,a in rows if f == caller and k == 'read' and n < entry]
        require(prior)
        n, read = prior[-1]
        require(read in reads and read[3] in args & targets)
        require([k for i,_,k,_ in rows if n < i < entry] == ['after','before'])
        return read[3]

    param = passage(main,middle,'1',b[1])
    forwarded = passage(middle,leaf,'1',param)
    via = passage(main,second,'3',coincident[1])
    passage(second,other,'1',via)
    plus, = events(leaf,'plus')
    def producer(f, operation, address):
        # The comparison and addition in the leaf reuse the same slot.
        # Demand a fresh copy at the actual operation's line.
        sites = {}
        latest = None
        for _,owner,kind,args in rows:
            if owner != f:
                continue
            if kind == 'before':
                sites[f] = args[5]
            if kind == 'read':
                latest = (sites[f], args)
            if kind == 'plus':
                require(latest is not None and latest[0] == sites[f])
                require(latest[1][1:] == [address,address,operation[0]])
                return
        raise ValueError('no producer')
    producer(leaf,plus,forwarded)
    x, a, total = assignment(middle,'2'), assignment(main,'2'), assignment(main,'4')
    def returned(child, parent, source, dest):
        leave, = [n for n,f,k,_ in rows if f == child and k == 'leave']
        next_rows = [r for r in rows if r[0] == leave+1]
        require(len(next_rows) == 1)
        _,f,k,push = next_rows[0]
        require(f == parent and k == 'move' and push[1] == dest)
        require([source,push[0]] in events(child,'move'))
        writes = [n for n,f,k,a in rows if f == parent and k == 'write' and a[0] == dest and n > leave]
        require(writes and [k for n,_,k,_ in rows if leave+1 < n < writes[0]] == ['after','before','local'])
    returned(leaf,middle,plus[2],x[0])
    rx, = [r for r in events(middle,'read') if r[1] == r[2] == x[1]]
    returned(middle,main,rx[3],a[0])
    use, = events(main,'plus')
    producer(main,use,a[1])
    require(use[2] == total[0] and [x[2],a[2],total[2]] == ['2','2','22'])
    heights = {args[0]:args[1:] for _,_,tag,args in rows if tag == 'after'}
    samples = [[n,f,*args,*heights[args[0]]] for n,f,tag,args in rows
               if tag == 'before' and args[3] in ('76','104')]
    assert {a[5] for a in samples} == {'76','104'}
    # Publish only session-local pseudonyms for storage addresses.
    ids = {}
    def label(v):
        return ids.setdefault(v, 'i'+str(len(ids))) if v.startswith('0x') else v
    focus = {main,middle,leaf,second,other,alt,*calls('CHANGE'),*calls('COUNTARGS'),bad,*blocks}
    trace = []
    sites = {}
    for n,f,k,args in rows:
        if f in focus:
            if k == 'before':
                sites[f] = [args[0],args[2],args[3],args[5],args[4],*heights[args[0]]]
            elif k == 'leave':
                trace.append([n,f,None,k,*map(label,args)])
            elif k != 'after':
                trace.append([n,f,sites.get(f),k,*map(label,args)])
    return dict(frames={f:frames[f][4:] for f in sorted(focus)}, transfers=trace,
                special=[[label(v) if isinstance(v,str) else v for v in s] for s in samples])
