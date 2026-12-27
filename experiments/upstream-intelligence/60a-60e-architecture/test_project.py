"""Exercise native hbmk2 builds and single-product slot resolution."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

from facts import calls, read_facts
from project import LAB, ROOT, fixture, manifest, run_build, witness


def test(area, hbmk):
    area.mkdir()
    app = area / "app"
    fixture(app)
    primary, alternate = area / "primary", area / "alternate"

    def build(work, **kwargs):
        proc, session = run_build(app, hbmk, work, **kwargs)
        assert proc.returncode == 0, session["trace"]
        return session, manifest(app, work, session)

    first, receipt = build(primary)
    selected = witness(primary, receipt)
    assert [row["provider"] for row in selected] == ["middle.o", "leaf.o"]
    assert len(first["compiled"]) == 4 and "job #2" in first["trace"]
    assert len({row["build"] for row in selected}) == 1
    warm, same = build(primary)
    assert not warm["compiled"] and same["build"] == receipt["build"]
    profile, other = build(alternate, alternate=True)
    profiles = {}
    for work in (primary, alternate):
        unit = read_facts(work / "independent.c.hbci8b")
        helper = unit["functions"]["HELPER:0"]["events"]
        profiles[work.name] = [a for kind, _, a, _ in helper if kind == "L"]
        assert len([row for row in calls(unit) if row["static"]]) == 2
    assert profiles == {"primary": [1], "alternate": [2]}, profiles
    assert len(profile["compiled"]) == 4
    try:
        witness(primary, other)
    except ValueError:
        mixed_refused = True
    else:
        raise AssertionError("accepted a receipt from another profile")

    original = (app / "app.hbm").read_text()
    (app / "app.hbm").write_text(original.replace("leaf.prg\n", ""))
    (app / "leaf.prg").unlink()
    failure, failed = run_build(app, hbmk, primary)
    assert failure.returncode and "HB_FUN_MYFUNC1" in failed["trace"], failed
    assert json.loads((primary / "receipt.json").read_text()) == receipt
    assert json.loads((primary / "session-status.json").read_text())["complete"] is False
    shutil.copyfile(LAB / "fixtures/alternate-leaf.prg", app / "alternate.prg")
    (app / "app.hbm").write_text(original.replace("leaf.prg", "alternate.prg"))
    swap, replacement = build(primary)
    switched = witness(primary, replacement)
    assert [row["provider"] for row in switched] == ["middle.o", "alternate.o"]
    assert swap["compiled"] == ["alternate"]
    make = subprocess.run(["make", "-n", "-B", "-C", str(ROOT / "src/rtl")],
                          capture_output=True, text=True, check=True, timeout=30)
    make_alert = [line for line in make.stdout.splitlines()
                  if "harbour" in line and "alert.prg" in line]
    assert make_alert
    return {"first": first["compiled"], "warm": warm["compiled"], "parallel": True,
            "profiles": profiles, "manifest": receipt, "selected": selected, "switched": switched,
            "absent_provider_status": failure.returncode, "mixed_receipt_refused": mixed_refused,
            "failed_receipt_preserved": True, "make_alert_dry_run": make_alert}


if __name__ == "__main__":
    print(json.dumps(test(*(Path(arg).resolve() for arg in sys.argv[1:])), indent=2))
