"""Frozen synthetic denominator, measured separately in two releases."""
from pathlib import Path
import json
import resource
import subprocess
import sys
import time

area = Path(sys.argv[1])
fixtures = Path(__file__).resolve().parent / "fixtures"
project = area / "corpus"
project.mkdir()
for version in ("base", "current"):
    for f in ("pair.prg", "reserve.prg", "choice.prg"):
        unit = project / f
        body = (fixtures / f).read_bytes()
        unit.write_bytes(body)
        cli = [area / version / "bin/hbci", "--project", project, "--state-dir",
               area / ("corpus-" + version), "--profile", unit.stem]

        def read(*args):
            p = subprocess.run([*cli, *args], capture_output=True)
            assert p.returncode in (0, 3), p.stderr
            return json.loads(p.stdout)

        read("init", "--file", f, "--mode", "0")
        result = read("index", "--details")
        index = result["units"][0]
        at = str(body.index(b"nInput") + 1)
        reply = read("rename-preview", "--at", f, "1", at, "--to", "otherValue")
        if reply["decision"] == "preview":
            target = area / f
            target.write_bytes(body)
            subprocess.run(["git", "apply", "-"], cwd=area, input=reply["diff"].encode(), check=True)
            assert target.read_bytes() == body.replace(b"nInput", b"otherValue")
            assert version == "current" and f != "choice.prg"
        else:
            assert "diff" not in reply and "changes" not in reply
            assert version == "base" or f == "choice.prg"
        samples = []
        if version == "current":
            for _ in range(5):
                start = time.perf_counter()
                row, = read("expression-origin", "--at", f, "2", str(body.splitlines()[1].index(b"Chr")+1))["rows"]
                samples.append(round(1000 * (time.perf_counter()-start), 3))
        assert unit.read_bytes() == body
        print(json.dumps(dict(version=version, file=f, index=index, update_ms=result["update_ms"],
                              samples_ms=samples, preview=reply,
                              peak_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss),
                         ensure_ascii=False))
