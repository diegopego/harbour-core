"""Exercise installed processes. All writes confined to a fresh private area."""
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import headers
from trial import elapsed, experiment, lab, root, stable

cli, client = map(Path, sys.argv[1:])
fixtures = lab / "fixtures"


def init(folder, profile, files, alt=False):
    def ask(*args):
        return json.loads(subprocess.check_output([cli, "--project", folder, "--profile", profile,
                                                  "--state-dir", area / "state", *args]))
    ask("init", "--mode", "0", *(flag for file in files for flag in ("--file", file)),
        *(["-I", "include"] if folder == root else []), *(["--without-c53"] if alt else []))
    cold = ask("index", "--details")
    assert cold["summary"]["accepted"] == len(files), cold
    return ask, cold


def core():
    alert, adir, third = ("src/rtl/" + name + ".prg" for name in ("alert", "adir", "achoice"))
    ask, index = init(root, "rtl11", [alert, adir, third])
    out = {}
    for file, line, col, to, count in [(alert, "28", "37", "cNormal", 11),
                                       (adir, "52", "10", "nEntries", 4),
                                       (alert, "28", "37", "cColorHigh", 0)]:
        page = ask("rename", "--at", file, line, col, "--to", to)
        via = json.loads(subprocess.check_output([client, cli, root, area / "state", "rtl11",
                                                  "rename", file, line, col, to]))
        assert stable(via) == stable(page), via
        assert page["decision"] == ("review" if count else "refused") and len(page["rows"]) == count, page
        if count == 11:
            assert [r["line"] for r in page["rows"]] == [28,53,53,54,57,57,59,60,60,61,80]
        out[to] = page
    for site, opts in [([alert,"53","22"], []), ([alert,"28","37"], ["--limit","2"]),
                       ([alert,"28","37"], ["--snapshot",str(index["snapshot"])])]:
        assert ask("rename", "--at", *site, "--to", "cNormal", *opts)["decision"] == "refused"
    out["static"] = ask("rename", "--at", third, "563", "17", "--to", "CheckHit")
    assert out["static"]["decision"] == "refused"
    for profile, site in (("unknown", alert), ("rtl11", "../outside.prg")):
        rejected = subprocess.run([cli, "--project", root, "--profile", profile,
                                   "--state-dir", area / "state", "rename", "--at", site,
                                   "28", "37", "--to", "cNormal"], capture_output=True)
        assert rejected.returncode and b"reason" in rejected.stderr + rejected.stdout
    return out


def tests():
    out = {}
    for name, file, reason in [("block","capture","Captura"), ("macro","dynamic","dinâmica"),
                               ("shadow","local","ocupado")]:
        ask, _ = init(fixtures, name, [file+".prg"], name=="shadow")
        page = ask("rename", "--at", file+".prg", "2", "10", "--to", "nTotal")
        assert page["decision"] == "refused" and reason in page["first_missing"], page
        out[name] = page["first_missing"]
    return out


with TemporaryDirectory(prefix="hbci-trial.", dir="/tmp") as temp:
    area = Path(temp)
    results = dict(version=json.loads(subprocess.check_output([cli, "version"])), trials=[])
    for case in [("local.prg",2,"nTotal",["declaration","R","R"]),
                 ("static.prg",7,"DoubleIt",["declaration","call","function_ref"]),
                 ("static.prg",10,"Dormant",["declaration","function_ref"])]:
        results["trials"].append(experiment(area, init, *case))
    results["core"] = core()
    inventory = json.loads(subprocess.check_output([cli, "--project", root, "inventory"]))
    assert "MAPA-HARBOUR" not in inventory["families"]
    assert inventory["families"]["contrib"][".hbp"] == 74
    results["contrib"] = inventory["families"]["contrib"]
    # Compare the exact eligible paths with the pre-import tree.
    extensions = {".prg", ".ch", ".hbp", ".hbc", ".hbm", ".c", ".h"}
    def universe(rev):
        listing = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", rev], cwd=root)
        return {p for p in listing.decode().splitlines() if Path(p).suffix.lower() in extensions
                and not p.startswith("experiments/")}
    assert universe("bfaf8eda91281200baa729affd0717355e7798b9") == universe("HEAD")
    results["non_experimental_paths"] = len(universe("HEAD"))
    results["controls"] = tests()
    shared = area / "shared"
    shared.mkdir()
    for file in ("bridge.ch", "shared.ch", "LeftSide.prg", "RightSide.prg"):
        (shared / file).write_bytes((fixtures / file).read_bytes())
    profiles = {}

    def open_profile(name, files, alt):
        ask, _ = init(shared, name, files, alt)
        profiles[name] = ask
        return ask

    results["headers"] = headers.check(open_profile)
    header = shared / "shared.ch"
    header.write_bytes(header.read_bytes().replace(b"ROUTE Twice", b"ROUTE Third"))
    for name, ask in profiles.items():
        stale = ask("rename", "--at", "LeftSide.prg", "3", "10", "--to", "nResult")
        assert stale["state"] == "stale" and not stale["rows"]
        updated = ask("update")
        assert updated["summary"]["collected"] == (0 if name == "subset" else 2), (name, updated)
        assert updated["summary"]["reused"] == int(name == "subset")
        calls = ask("pp-calls")
        targets = sorted(row["name"] for row in calls["rows"])
        assert targets == {"direct":["FIXED","THIRD"], "alternate":["FIXED","OTHER"],
                           "subset":["THIRD"]}[name], targets
        results["headers"][name]["after_header"] = dict(targets=targets, snapshot=updated["snapshot"],
                                                       collected=updated["summary"]["collected"],
                                                       reused=updated["summary"]["reused"])

    results["startup_ms"] = []
    for _ in range(6):
        tick = perf_counter()
        subprocess.check_output([cli, "version"])
        results["startup_ms"].append(elapsed(tick))
    results["state_bytes"] = sum(p.stat().st_size for p in (area/"state").rglob("*") if p.is_file())
    results["child_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(json.dumps(results, ensure_ascii=False, indent=2))
