"""Exercise the installed CLI against original PRGs and two native providers."""
import json
from pathlib import Path
import subprocess
import sys

CORE = Path(__file__).resolve().parents[4]
TOOL = Path(__file__).resolve().parents[1]
area = Path(sys.argv[1]).resolve()
prefix = area / "prefix"
project = area / "project"
project.mkdir()
subprocess.run([sys.executable, "-B", TOOL / "install.py", "install",
                "--prefix", prefix, "--compiler-source", CORE], check=True, capture_output=True)


def cli(*args, root=project, profile="default"):
    run = subprocess.run([prefix / "bin/hbci", "--state-dir", area / "state", "--project", root,
                          "--profile", profile, *map(str, args)], check=False,
                         capture_output=True, timeout=180)
    assert run.returncode == 0, (args, run.stderr.decode())
    return json.loads(run.stdout)


def uses(build, name, **args):
    return cli("uses", "--name", name, "--build", build, "--details", **args)["rows"][0]


(project / "caller.prg").write_text("""PROCEDURE Demo()
   ? CycleProvider(), Embedded()
   RETURN

#pragma BEGINDUMP
#include "hbapi.h"
HB_FUNC( EMBEDDED ) { hb_retni( 7 ); }
#pragma ENDDUMP
""")
for name, value in (("first", 1), ("second", 2)):
    (project / f"{name}.c").write_text(
        '#include "hbapi.h"\n#include "cycle4.h"\n'
        f'HB_FUNC( CYCLEPROVIDER ) {{ hb_retni( {value} + OFFSET ); }}\n')
early, late = project / "early", project / "late"
early.mkdir()
late.mkdir()
(late / "cycle4.h").write_text("#define OFFSET 0\n")
libdir = CORE / "lib/linux/gcc"
modes = {}
for mode in range(4):
    profile = f"gc{mode}"
    args = dict(profile=profile)
    cli("init", "--file", "caller.prg", "--mode", mode, **args)
    indexed = cli("index", **args)
    assert indexed["summary"]["accepted"] == 1, indexed
    native = cli("observe-link", "--unit", "caller.prg", "--lib-dir", libdir,
                 "-I", early, "-I", late, "-I", CORE / "include", "--archive", "first.c", "--archive", "second.c",
                 "--reverse", **args)
    assert native["link_status"] == 0, native
    first = uses(native["build"], "CycleProvider", **args)
    second = uses(native["alternate"], "CycleProvider", **args)
    embedded = uses(native["build"], "Embedded", **args)
    assert first["link"]["selection"]["provider_source"] == "first.c", first
    assert second["link"]["selection"]["provider_source"] == "second.c", second
    assert embedded["conclusion"] == "implementation_c_proven", embedded
    modes[profile] = dict(snapshot=indexed["snapshot"], first=first["link"]["selection"],
                          second=second["link"]["selection"], embedded=embedded["link"]["object_destination"])
missing = cli("observe-link", "--unit", "caller.prg", "--lib-dir", libdir, "-I", CORE / "include", profile="gc0")
assert missing["link_status"] != 0, missing
assert not uses(missing["build"], "CycleProvider", profile="gc0")["link"]["selection"]
core = dict(root=CORE, profile="core-fixtures")
cli("init", "--make", "rtl", "--file", "src/rtl/alert.prg", **core)
cli("index", **core)
alert = cli("observe-link", "--unit", "src/rtl/alert.prg", **core)
observed = {name: uses(alert["build"], name, **core)["link"] for name in ("hb_ColorIndex", "hb_gtAlert")}
assert all(item["archive_candidates"] and item["selection"] for item in observed.values()), observed
(early / "cycle4.h").write_text("#define OFFSET 10\n")
old = cli("uses", "--unit", "caller.prg", "--name", "CycleProvider",
          "--build", first["link"]["build"], profile="gc3")
assert old["state"] == "current" and old["build"]["state"] == "desatualizado", old
history = cli("uses", "--unit", "caller.prg", "--name", "CycleProvider", "--snapshot", old["snapshot"],
              "--build", first["link"]["build"], profile="gc3")
assert history["rows"][0]["link"]["selection"], history
print(json.dumps(dict(modes=modes, missing=missing["link_status"], alert=observed,
                      current=old["build"]["state"], history=history["build"]["state"]), indent=2)
      .replace(str(area), "$AREA").replace(str(CORE), "$CORE"))
