"""Install nothing. Prepare one new disposable fixture and its pinned receipt."""
from pathlib import Path
import shutil
import sys

from public import Project, build, check, digest, lab, overlay, run

area, cli, client = map(Path, sys.argv[1:])
source = area / "source"
source.mkdir()
for name in ("dispatch.prg", "provider.prg", "amount.ch", "delta.ch"):
    shutil.copyfile(lab / "fixtures" / name, source / name)
p = Project(area, source, "dispatch", cli, client, ["dispatch.prg", "provider.prg"])
assert p.ask("index")["summary"]["accepted"] == 2
overlay(area)
trace = run(build(area, source))
check(trace)
trace["inputs"] = {file.name: digest(file) for file in source.iterdir()}
pin = p.attach(area / "session.json", "Result", trace, "vm")
p.compare("Result", pin)
print(pin)
