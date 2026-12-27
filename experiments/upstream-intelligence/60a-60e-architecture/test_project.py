"""Exercise native hbmk2 builds and single-product slot resolution."""
import json
import os
import resource
import shlex
from pathlib import Path
import shutil
import subprocess
import sys

from facts import calls, read_facts
from project import LAB, ROOT, digest, fixture, manifest, run_build, witness


def runtime_observation(product):
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
        resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))

    command = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
               "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
               "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
               "--ro-bind", product, "/fixture", "--chdir", "/", "--", "/fixture"]
    artifact = digest(product)
    result = subprocess.run(command, env=dict(PATH=os.defpath, LC_ALL="C", HOME="/", TMPDIR="/"),
                            capture_output=True, text=True, stdin=subprocess.DEVNULL,
                            timeout=6, preexec_fn=limits)
    if result.returncode != 0:
        return {"status": result.returncode, "product": artifact, "error": result.stderr.strip()}
    values = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    assert values == ["22"] and digest(product) == artifact
    return {"status": 0, "product": artifact, "output": values}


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
    observed = runtime_observation(primary / "app")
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
    exact = area / "exact-source"
    fixture(exact)
    (exact / "independent.prg").unlink()
    hbm = exact / "app.hbm"
    hbm.write_text(hbm.read_text().replace("independent.prg\n", ""))
    exact_work = area / "exact-work"
    exact_proc, exact_session = run_build(exact, hbmk, exact_work)
    assert exact_proc.returncode == 0 and len(exact_session["compiled"]) == 3, exact_session
    exact_receipt = manifest(exact, exact_work, exact_session)
    exact_calls = witness(exact_work, exact_receipt)
    exact_runtime = runtime_observation(exact_work / "app")
    make = subprocess.run(["make", "-n", "-B", "-C", str(ROOT / "src/rtl")],
                          capture_output=True, text=True, check=True, timeout=30)
    make_alert = [line for line in make.stdout.splitlines()
                  if "harbour" in line and "alert.prg" in line]
    assert len(make_alert) == 1
    _, _, include, *flags = shlex.split(make_alert[0])
    assert include.endswith("/include")
    make_area = area / "make-replay"
    make_area.mkdir()
    command = [hbmk.with_name("harbour"), ROOT / "src/rtl/alert.prg",
               f"-i{ROOT / 'include'}", *flags]
    env = dict(PATH=os.defpath, LC_ALL="C", TMPDIR=str(make_area))
    subprocess.run(command, cwd=make_area, env=env, capture_output=True, check=True, timeout=15)
    reference_c = (make_area / "alert.c").read_bytes()
    subprocess.run(command, cwd=make_area, env=dict(env, HBCI8B="1"),
                   capture_output=True, check=True, timeout=15)
    assert reference_c == (make_area / "alert.c").read_bytes()
    make_stats = read_facts(make_area / "alert.c.hbci8b")["stats"]
    return {"first": first["compiled"], "warm": warm["compiled"], "parallel": True,
            "profiles": profiles, "manifest": receipt, "selected": selected, "switched": switched,
            "absent_provider_status": failure.returncode, "mixed_receipt_refused": mixed_refused,
            "failed_receipt_preserved": True, "runtime": observed,
            "exact_three_prgs": {"manifest": exact_receipt, "selected": exact_calls,
                                 "runtime": exact_runtime},
            "make_alert_dry_run": make_alert, "make_alert_replay": make_stats}


if __name__ == "__main__":
    print(json.dumps(test(*(Path(arg).resolve() for arg in sys.argv[1:])), indent=2))
