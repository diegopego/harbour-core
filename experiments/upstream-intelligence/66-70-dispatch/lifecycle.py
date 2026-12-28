from probe import lab, run, digest, hbmk
from pathlib import Path
import subprocess
import json
import sys

area = Path(sys.argv[1])
host = area / "host"
file = lab / "hrb/file.prg"
subprocess.run([hbmk, lab / "hrb/host.prg", "-q0", "-quiet", "-gtcgi", "-gc0", "-o" + str(host)],
               cwd=area, check=True, stdout=sys.stderr)
sessions = []
for mode in range(4):
    for order in ("AB", "BA"):
        trace = run(host, (order, str(mode)), (file,))
        events = [json.loads(line) for line in trace.pop("stdout").splitlines() if line.strip()]
        trace["inputs"] = {name: digest(lab / "hrb" / name) for name in ("host.prg", "file.prg")}
        trace.update(events=events, order=order, mode=mode, physical=digest(file))
        sessions.append(trace)
        assert ["failed", 6102] in events
        a, b = order
        loads = [e for e in events if e[0] == "load"]
        modules = dict(zip("ABC", events[0][1:4]))
        assert len(set(modules.values())) == 3
        assert [e[1] for e in loads] == [modules[key] for key in order + a + "C"]
        assert [e[-1] for e in loads] == [a, b if mode else a, a, "C"]
        assert [e[-2] for e in loads] == [mode != 3, mode == 2, mode in (0, 2), mode in (0, 2)], loads
        states = [e for e in events if e[0] not in ("modules", "load") and len(e) == 5]
        current = [None, None, a, a, a, None, a, None, "C", None]
        existing = ["host"] * 10
        if mode == 1:
            current[6:] = [None] * 4
        if mode == 2:
            current[3:5] = [b, None]
            existing = ["host", "host", a, b, None, None, a, None, None, None]
        if mode == 3:
            current = [None] * 10
        assert [e[-1] for e in states[::2]] == current
        assert [e[-1] for e in states[1::2]] == existing
        assert [e[2] for e in states[::2]] == [False, False] + [mode != 3] * 8
        assert all(e[3] == (e[4] is not None) for e in states)
assert len({t["session"] for t in sessions}) == 8
if len(sys.argv) > 2:
    from public import Project
    cli, client = map(Path, sys.argv[2:])
    p = Project(area, lab / "hrb", "hrb", cli, client, ["host.prg", "file.prg"])
    assert p.ask("index")["summary"]["accepted"] == 2
    for i, trace in enumerate(sessions):
        trace["events"].insert(0, ["config", trace["mode"], trace["order"], trace["physical"]])
        pin = p.attach(area / f"hrb{i}.json", "CollisionTen", trace, "hrb")
        result = (p.compare if i in (0, 5) else p.query)("CollisionTen", pin)
        assert result["entry"]["scope"]["session"] == trace["session"]
        assert len(result["rows"]) == 17
print(json.dumps(sessions))
