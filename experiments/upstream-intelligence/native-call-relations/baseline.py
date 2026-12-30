"""Two isolated profiles on the same single source."""
from pathlib import Path
import json
import subprocess
import sys

lab = Path(__file__).resolve().parent
t = Path(sys.argv[1])
report = {}
for version in ("base","current"):
    cmd = [t/version/"bin/hbci","--state-dir",t/("compare-"+version),
           "--project",lab/"fixtures","--profile","chain"]

    def cli(*args):
        return json.loads(subprocess.check_output([*cmd,*args]))

    cli("init","--mode","0","--file","main.prg")
    result = cli("index","--details")
    calls = cli("callees")["rows"]
    assert [c["state"] for c in calls] == ["local_compiler"]*2
    origins = [cli("expression-origin","--at","main.prg",line,"15")["rows"][0] for line in ("3","8")]
    assert all(o["decision"] == "symbol-selected" for o in origins)
    report[version] = dict(update_ms=result["update_ms"], units=result["units"], calls=calls, origins=origins)
print(json.dumps(report,indent=2,ensure_ascii=False).replace(str(lab/"fixtures"),"$PROJECT"))
