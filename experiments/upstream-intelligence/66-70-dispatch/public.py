"""Exercise installed processes. Evidence is pinned to exactly one snapshot."""
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import perf_counter

from check import check
from ledger import envelope, negatives, save, validate
from probe import build, digest, lab, overlay, root, run


class Project:
    def __init__(self, area, source, profile, cli, client, files, extra=()):
        self.profile, self.client, self.cli = profile, client, cli
        self.source, self.state = source, area / "state"
        self.prefix = [cli, "--project", source, "--state-dir", self.state, "--profile", profile]
        direct = ["--mode", "0", "-I", root / "include"] if files else []
        self.ask("init", *direct, *extra,
                 *(arg for file in files for arg in ("--file", file)))

    def ask(self, *args, fail=False):
        started = perf_counter()
        result = subprocess.run([*self.prefix, *args], capture_output=True)
        self.ms = round(1000 * (perf_counter() - started), 3)
        self.size = len(result.stdout)
        if fail:
            assert result.returncode, args
            return result.stderr.decode()
        assert not result.returncode, result.stderr[:600]
        return json.loads(result.stdout)

    def query(self, name, pin="", *extra, fail=False):
        return self.ask("dispatch", "--name", name, "--limit", "100",
                        *(["--evidence", pin] if pin else []), *extra, fail=fail)

    def compare(self, name, pin="", history=""):
        page = self.query(name, pin, *(["--snapshot", str(history)] if history else []))
        assert page["schema"] == "hbci.dispatch" and page["version"] == 1 and not page["next_offset"]
        result = json.loads(subprocess.check_output([self.client, self.cli, self.source, self.state,
                           self.profile, "dispatch", name, "1", pin, str(history), "5"]))
        for key in ("entry", "rows", "state", "gaps", "snapshot"):
            assert result[key] == page[key], key
        return page

    def attach(self, path, name, trace, kind):
        page = self.query(name)
        assert page["state"] == "current" and not page["summary"]["refused"]
        binding = page["entry"]["binding"]
        doc = envelope(trace, binding, kind)
        validate(doc, binding)
        negatives(doc)
        return save(path, doc)


def projection(rows):
    def normalize(x):
        if isinstance(x, dict):
            return {k: normalize(v) for k, v in x.items() if k != "module"}
        if isinstance(x, list):
            return list(map(normalize, x))
        if isinstance(x, str) and x.count(":") == 2 and x.split(":")[1].isdigit():
            return x.split(":")[-1]
        return x
    return normalize(rows)


def sample(p, name, pin, expected):
    samples = []
    for _ in range(6):
        p.ask("version")
        init = p.ms
        response = p.query(name, pin)
        assert response["rows"] == expected
        samples.append(dict(version=init, process=p.ms, bytes=p.size, rows=response["row_bytes"], **response["ms"]))
    started = perf_counter()
    raw = subprocess.check_output(["/usr/bin/python3", "-B", lab / "batch.py", *p.prefix,
                                   "dispatch", "--name", name, "--limit", "100", "--evidence", pin])
    batch = (perf_counter() - started) * 1000
    pages = [json.loads(line) for line in raw.splitlines()]
    assert len(pages) == 6
    for page in pages:
        assert {k: v for k, v in page.items() if k != "ms"} == {k: v for k, v in response.items() if k != "ms"}
    return dict(fresh=samples, batch_ms=round(batch, 3), batch_bytes=len(raw),
                batch_stages=[page["ms"] for page in pages])


def summary(result, ms):
    return dict(ms=ms, reused=result["summary"]["reused"], collected=result["summary"]["collected"],
                **{key: round(sum(u.get(key, 0) for u in result["units"]), 3)
                   for key in ("collect_ms", "decode_ms", "persist_ms", "stream_bytes")})


def replace(path, old, new):
    stamp = path.stat().st_mtime_ns
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))
    os.utime(path, ns=(stamp, stamp))


def exercise(area, cli, client):
    source = area / "source"
    source.mkdir()
    for f in (lab / "fixtures").iterdir():
        if f.suffix in (".prg", ".ch"):
            shutil.copyfile(f, source / f.name)
    files = ["dispatch.prg", "provider.prg"]
    proof = overlay(area)
    p = Project(area, source, "dispatch", cli, client, files)
    report = dict(proof=proof, runs={})
    previous = None
    for label, delta, external in (("cold", 10, 106), ("header", 11, 106),
                                   ("class", 11, 106), ("provider", 11, 206)):
        started = perf_counter()
        if label == "header":
            replace(source / "amount.ch", "10", "11")
        if label == "class":
            replace(source / files[0], "VAR callback", "VAR callback, extra")
        if label == "provider":
            replace(source / files[1], "100", "200")
        if previous:
            assert p.query("Result")["state"] == "stale"
        index = p.ask("index" if not previous else "update", "--details")
        metrics = summary(index, p.ms)
        result = p.query("Result")
        metrics["first_static_ms"] = round((perf_counter()-started)*1000, 3)
        before = {f.name: digest(f) for f in source.iterdir()}
        trace = run(build(area, source))
        trace["inputs"] = before
        rows = check(trace, delta, external)
        assert before == {f.name: digest(f) for f in source.iterdir()}
        pin = p.attach(area / (label + ".json"), "Result", trace, "vm")
        if label == "cold":
            wrong = dict(trace, inputs=before | {"provider.prg": "0" * 64})
            bad_pin = p.attach(area / "foreign.json", "Result", wrong, "vm")
            assert "sources" in p.query("Result", bad_pin, fail=True)
        page = p.query("Result", pin)
        metrics["first_observed_ms"] = round((perf_counter()-started)*1000, 3)
        assert page["rows"][:len(result["rows"])] == result["rows"]
        assert len([r for r in page["rows"] if r["kind"] == "candidate"]) == 4
        assert len([r for r in page["rows"] if r["kind"] == "dynamic"]) == 3
        assert [r["evidence"] for r in page["rows"] if r["kind"] == "observed"] == rows
        assert p.compare("Result", pin)["rows"] == page["rows"]
        if previous:
            old, old_pin = previous
            assert "snapshot" in p.query("Result", old_pin, fail=True)
            assert p.compare("Result", old_pin, old["snapshot"])["rows"] == old["rows"]
        else:
            assert p.ask("uses", "--name", "NeverCalled")["rows"][0]["kind"] == "function_ref"
            assert p.ask("uses", "--name", "ExternalResult")["rows"][0]["state"] == "external_candidate"
            assert "digest" in p.query("Result", "0"*64 + pin[64:], fail=True)
            report["samples"] = sample(p, "Result", pin, page["rows"])
            warm = p.ask("update", "--details")
            report["warm"] = summary(warm, p.ms)
            assert warm["summary"]["reused"] == 2
        previous = page, pin
        clean = Project(area, source, "clean-" + label, cli, client, files)
        clean_index = clean.ask("index", "--details")
        metrics["clean_ms"] = clean.ms
        assert clean_index["summary"]["accepted"] == 2
        assert projection(clean.query("Result")["rows"]) == projection(result["rows"])
        assert "snapshot" in clean.query("Result", pin, fail=True)
        metrics.update(session=trace["session"], artifact=trace["artifact"], inputs=before,
                       clean_equal=True, effects=[r["caller_write"]["value"] for r in rows if "caller_write" in r],
                       external=rows[9]["returned"])
        report["runs"][label] = metrics
    reserve = Project(area, source, "reserve", cli, client, files, ("--without-c53",))
    assert reserve.ask("index")["summary"]["accepted"] == 2
    reserve.compare("Result")
    assert "snapshot" in reserve.query("Result", pin, fail=True)
    assert p.compare("UnknownName")["gaps"]
    # A deliberate failed acquisition must never authorize replay as current.
    path = source / files[1]
    old = path.read_bytes()
    path.write_text("FUNCTION Bad(\n")
    assert p.query("Result")["state"] == "stale"
    failed = p.ask("update")
    assert failed["summary"]["refused"] == 1
    assert p.query("Result", pin, fail=True)
    assert p.compare("Result", pin, page["snapshot"])["rows"] == page["rows"]
    path.write_bytes(old)
    assert p.ask("update")["summary"]["accepted"] == 2
    report["failure"] = failed["summary"]
    deep = source / "depth.prg"
    lines = ['#include "hbclass.ch"', 'FUNCTION ProbeDepth()', '   RETURN Depth104():Stress()']
    for i in range(105):
        parent = f" INHERIT Depth{i-1}" if i else ""
        lines.extend([f"CREATE CLASS Depth{i}{parent}", f"   METHOD Stress() INLINE {i}", "ENDCLASS"])
    deep.write_text("\n".join(lines) + "\n")
    limits = Project(area, source, "limits", cli, client, [deep.name])
    assert limits.ask("index")["summary"]["accepted"] == 1
    first = limits.query("Stress")
    last = limits.ask("dispatch", "--name", "Stress", "--offset", str(first["next_offset"]),
                      "--expect-snapshot", str(first["snapshot"]))
    full = first["rows"] + last["rows"]
    assert len({r["evidence"]["id"] for r in full if r["kind"] == "candidate"}) == 105
    assert last["next_offset"] is None and len(full) == 106
    assert limits.ask("dispatch", "--name", "Stress", "--limit", "101", fail=True)
    assert limits.ask("dispatch", "--name", "Stress", "--expect-snapshot", "0", fail=True)
    report["page_sizes"] = [len(first["rows"]), len(last["rows"])]
    planned = Project(area, root, "hbp", cli, client, [], ("--hbp", "contrib/hbformat/hbformat.hbp",
                                                           "--hbmk2", root / "bin/linux/gcc/hbmk2"))
    report["hbformat_hbp"] = planned.ask("index")["summary"]
    assert report["hbformat_hbp"]["accepted"] == 2
    replay = planned.compare("UnknownSelector")
    real = Project(area, root, "format", cli, client, ["contrib/hbformat/hbfmtcls.prg"])
    assert real.ask("index")["summary"]["accepted"] == 1
    real_page = real.compare("UnknownSelector")
    report["hbformat_dynamic"] = [r["evidence"]["site"][1] for r in real_page["rows"] if r["kind"] == "dynamic"]
    assert 832 in report["hbformat_dynamic"]
    assert [r["evidence"]["site"] for r in replay["rows"]] == [r["evidence"]["site"] for r in real_page["rows"]]
    report["state_bytes"] = sum(f.stat().st_size for f in p.state.rglob("*") if f.is_file())
    report["peak_child_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return report


if __name__ == "__main__":
    print(json.dumps(exercise(*map(Path, sys.argv[1:])), indent=2))
