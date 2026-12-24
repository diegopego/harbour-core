"""Replay the published sessions and measure the causal presentation."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter

from consult import HERE, Presentation, line

sys.path.insert(0, str(HERE.parent / "spike-03"))
from replay import walk
from review_compact import byte_count, json_line, replay_facts
from test_query import client, edit, fixture


def load(path):
    return [json.loads(row) for row in path.read_text().splitlines()]


def replay(work, archive, variant):
    with tempfile.TemporaryDirectory(prefix="spike04-replay-") as temp:
        root = Path(temp) / "project"
        shutil.copytree(HERE.parent / "spike-03/cases/new", root)
        with (root / "new.hbp").open("a") as hbp:
            hbp.write("-w3\n")
        versions = {"@WORK": str(work), "@WARNING_ROOT": str(root)}
        cursors = {}
        with client(work, variant) as (ask, trace):
            for row in archive:
                request, expected = row["request"], row["response"]
                if isinstance(request, str):
                    actual = ask(invalid=request.encode(), ok=expected["ok"])
                else:
                    req = walk(request, versions)
                    if request.get("cursor") in cursors:
                        req["cursor"] = cursors[request["cursor"]]
                    req.pop("id")
                    actual = ask(ok=expected["ok"], **req)
                    if actual["ok"] and req["op"] in {"open", "update"}:
                        versions[expected["snapshot"]] = actual["snapshot"]
                if expected.get("nextCursor"):
                    cursors[expected["nextCursor"]] = actual["nextCursor"]
                assert actual == walk(expected, cursors | versions), (request, actual, expected)
        return trace


def project(rows):
    view = Presentation("abcd1234")
    return [view.show(row) for row in rows]


def counts(trace):
    archive, responses = byte_count(trace)
    summaries = project(responses)
    for end in range(1, len(responses) + 1):
        assert project(responses[:end]) == summaries[:end]
        assert project(responses[:end] + [{"ok": False, "error": {"code": "changed"}}]
                       * (len(responses) - end))[:end] == summaries[:end]
    return dict(requests=len(trace), request_bytes=archive["request_bytes"],
                jsonl_response_bytes=archive["raw_response_bytes"],
                compact_exposed_bytes=sum(len(line(row)) for row in summaries),
                batch_total_bytes=archive["compact_total_bytes"],
                dense_omitted_payload_bytes=sum(
                    len(line(raw)) - len(line({k: v for k, v in short.items() if k != "details"}))
                    for raw, short in zip(responses, summaries)))


def controls(trace):
    view = Presentation()
    responses = [entry["response"] for entry in trace]
    shown = [view.show(row) for row in responses]
    call = shown[1]["occurrences"][0]
    assert call["resolution"] == "candidate" and call["emission"] == "unknown"
    assert call["candidates"][0]["source"]["line"] == 1
    assert shown[4]["physicalIntervals"] == responses[4]["physicalIntervals"] and shown[4]["truncated"]
    diagnostic = shown[2]
    assert not diagnostic["valid"] and diagnostic["incomplete"]
    assert "E0020" in diagnostic["diagnostics"][0]["text"] and "hrb" not in diagnostic
    request = dict(id=20, op="detail", handle=diagnostic["details"], snapshot=diagnostic["snapshot"])
    recovered = view.detail(request)
    assert recovered["response"] == responses[2]
    assert view.detail(request | {"snapshot": shown[3]["snapshot"]})["error"]["code"] == "snapshot_mismatch"
    assert Presentation().detail(request)["error"]["code"] == "expired_detail"
    view.show(dict(snapshot=request["snapshot"], released=True))
    assert view.detail(request)["error"]["code"] == "expired_detail"
    for _ in range(65):
        view.show(responses[2])
    assert len(view.saved) == 64 and view.detail(request)["error"]["code"] == "expired_detail"
    return dict(request_bytes=len(line(request)), exposed_bytes=len(line(recovered)))


def short_runs(work, checkout):
    results = {}
    for repetitions in (1, 8):
        view = Presentation()
        start = perf_counter()
        timings = []
        with client(work) as (ask, trace):
            base = ask("open", project="cases/demo/demo.hbp")
            opened = perf_counter()
            for _ in range(repetitions):
                before = perf_counter()
                ask("references", snapshot=base["snapshot"], file="service.prg",
                    name="Worker", detail=True)
                timings.append(round(1000 * (perf_counter() - before), 3))
            change = edit(fixture("demo", "app.prg"), "app.prg", "Worker", "Spare", "TWICE")
            before = perf_counter()
            overlay = ask("update", snapshot=base["snapshot"], changes=[change])
            update_ms = round(1000 * (perf_counter() - before), 3)
        summaries = [view.show(row["response"]) for row in trace]
        req = dict(id=99, op="detail", handle=summaries[1]["details"], snapshot=base["snapshot"])
        recovered = view.detail(req)
        assert recovered["response"] == trace[1]["response"]
        results[str(repetitions)] = dict(open_ms=round(1000 * (opened - start), 3),
            query_ms=timings, warm_update_ms=update_ms, rebuilt=overlay["rebuilt"],
            **counts(trace), followup_request_bytes=len(line(req)), followup_response_bytes=len(line(recovered)))
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "sample"
        shutil.copytree(checkout / "tests/ast/hooks/project", root)
        with client(work) as (ask, _):
            opened = ask("open", root=str(root), project="example.hbp")
            results["existing_hbp"] = {k: opened[k] for k in ("profile", "modules", "valid")}
    return results


def shell_comparison(work):
    root = HERE / "fixtures/cedro"
    results = {}
    for mode in ("full", "compact"):
        start = perf_counter()
        with subprocess.Popen([sys.executable, "-B", HERE / "consult.py", "--work", work,
                               "--format", mode], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            def ask(**fields):
                data = line(fields)
                proc.stdin.write(data)
                proc.stdin.flush()
                output = proc.stdout.readline()
                row = json.loads(output)
                assert row["ok"], row
                return row, len(data), len(output)

            try:
                opened, sent, received = ask(id=1, op="open", root=str(root), project="projeto.hbp")
                start_query = perf_counter()
                answer, query_in, query_out = ask(id=2, op="references", snapshot=opened["snapshot"],
                    file="oficina.prg", name="Medida")
                assert answer["declaration"]["source"]["line"] == 1 and answer["totalKnown"] == 1
                took = perf_counter()
                results[mode] = dict(cold_ms=round(1000 * (start_query - start), 3),
                    warm_ms=round(1000 * (took - start_query), 3), request_bytes=sent + query_in,
                    exposed_bytes=received + query_out)
            finally:
                proc.stdin.close()
        assert proc.returncode == 0
    command = ["rg", "-n", "FUNCTION Medida", "oficina.prg"]
    start = perf_counter()
    direct = subprocess.check_output(command, cwd=root)
    assert direct == b"1:FUNCTION Medida()\n"
    results["rg"] = dict(elapsed_ms=round(1000 * (perf_counter() - start), 3),
                         command_bytes=len(" ".join(command).encode()) + 1, exposed_bytes=len(direct))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    source = HERE.parent / "spike-03/results"
    paths = (source / "session.jsonl", source / "review/additional-B.jsonl",
             source / "review/additional-C.jsonl")
    archived = [load(path) for path in paths]
    live = [replay(work, trace, variant) for trace, variant in zip(archived, ("B", "B", "C"))]
    for trace, variant in zip(live[1:], ("B", "C")):
        replay_facts(*([row["response"] for row in stream] for stream in (live[0], trace)), variant)
    normalized = [counts(trace) for trace in archived]
    assert sum(row["request_bytes"] + row["jsonl_response_bytes"] for row in normalized) == 41743
    assert sum(row["batch_total_bytes"] for row in normalized) == 28254
    detail = controls([live[0][0], live[0][1], *live[1][2:4], live[0][4]])
    args.output.write_text(json.dumps(dict(normalized=normalized, live=[counts(trace) for trace in live],
        diagnostic_followup=detail, micro=short_runs(work, HERE.parents[2]),
        shell=shell_comparison(work)), indent=2) + "\n")


if __name__ == "__main__":
    main()
