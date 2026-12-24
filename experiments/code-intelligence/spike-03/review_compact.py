"""Measure an offline, lossless projection of the recorded JSONL responses."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from replay import canonicalize, walk
from review import oracle, put
from test_query import client, edit, fixture, point
from measure import ORACLE

HERE = Path(__file__).resolve().parent
SESSION_FIELDS = ("limits", "compilerRevision", "variant", "encoding", "schema")
OBJECT_FIELDS = {"source", "target", "candidates", "declaration", "coverage", "modules", "options", "includes"}


def json_line(value, *, dense=False):
    kwargs = dict(separators=(",", ":"), ensure_ascii=False) if dense else dict(ensure_ascii=True)
    return (json.dumps(value, **kwargs) + "\n").encode("utf-8")


def key(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def objects(value):
    if isinstance(value, dict):
        if {"$ref", "$meta"} & value.keys():
            raise ValueError("reserved projection marker in source text")
        for field, item in value.items():
            if field in OBJECT_FIELDS and isinstance(item, (dict, list)):
                yield key(item)
            yield from objects(item)
    elif isinstance(value, list):
        for item in value:
            yield from objects(item)


def project(responses):
    session = {}
    for field in SESSION_FIELDS:
        values = [r[field] for r in responses if field in r]
        if len(values) > 1 and len({key(v) for v in values}) == 1 and len(key(values[0]).encode()) > 20:
            session[field] = values[0]
    repetitions = Counter(item for response in responses for item in objects(response))
    indexes = {item: n for n, item in enumerate(sorted(item for item, count in repetitions.items()
                                                       if count > 1 and len(item.encode()) > 24))}

    def compact(value):
        if isinstance(value, dict):
            fields = {}
            for field, item in value.items():
                reference = indexes.get(key(item)) if field in OBJECT_FIELDS and isinstance(item, (dict, list)) else None
                fields[field] = {"$ref": reference} if reference is not None else compact(item)
            return fields
        if isinstance(value, list):
            return [compact(item) for item in value]
        return value

    header = dict(invariants=session, objects=[json.loads(item) for item in indexes])
    packed = []
    for raw in responses:
        used = [field for field in session if field in raw]
        row = compact({name: value for name, value in raw.items() if name not in session})
        if used:
            row["$meta"] = used
        packed.append(row)
    return header, packed


def recover(header, packed):
    def expand(value):
        if isinstance(value, dict):
            if "$ref" in value:
                return header["objects"][value["$ref"]]
            return {field: expand(item) for field, item in value.items()}
        if isinstance(value, list):
            return [expand(item) for item in value]
        return value

    return [dict(expand({field: value for field, value in row.items() if field != "$meta"}),
                 **{field: header["invariants"][field] for field in row.get("$meta", [])})
            for row in packed]


def byte_count(transcript):
    requests = [((row["request"] + "\n").encode() if isinstance(row["request"], str)
                 else json_line(row["request"])) for row in transcript]
    responses = [row["response"] for row in transcript]
    metadata, packed = project(responses)
    recovered = recover(metadata, packed)
    assert recovered == responses
    raw = sum(len(json_line(row)) for row in responses)
    dense = sum(len(json_line(row, dense=True)) for row in responses)
    metadata_bytes = len(json_line(metadata, dense=True))
    payload_bytes = sum(len(json_line(row, dense=True)) for row in packed)
    request_bytes = sum(map(len, requests))
    assert raw > metadata_bytes + payload_bytes
    return dict(request_count=len(requests), request_bytes=request_bytes,
                raw_response_bytes=raw, dense_response_bytes=dense,
                metadata_bytes=metadata_bytes, packed_payload_bytes=payload_bytes,
                raw_total_bytes=raw + request_bytes,
                compact_total_bytes=metadata_bytes + payload_bytes + request_bytes,
                saved_bytes=raw - metadata_bytes - payload_bytes, dictionary_objects=len(metadata["objects"]),
                session_invariants=list(metadata["invariants"])), recovered


def extra_session(work, variant):
    with client(work, variant) as (ask, transcript):
        before = ask("open", project="cases/edit/edit.hbp")["snapshot"]
        raw = fixture("edit", "edit.prg")
        broken = ask("update", snapshot=before,
                     changes=[edit(raw, "edit.prg", 'OutStd( "draft" )', 'OutStd( "draft"')])
        ask("diagnostics", snapshot=broken["snapshot"])
        ask("diagnostics", snapshot=before)
        coordinate = point(fixture("profile", "profile.ch"), "profile.ch", "Worker")
        for profile in ("default", "own-worker"):
            opened = ask("open", project="cases/profile/variant.hbp", profile=profile)
            ask("resolve", snapshot=opened["snapshot"], **coordinate)
        with TemporaryDirectory(prefix="spike03-warnings-", dir=work) as temp:
            root = Path(temp) / "project"
            shutil.copytree(HERE / "cases/new", root)
            with (root / "new.hbp").open("a") as hbp:
                hbp.write("-w3\n")
            opened = ask("open", root=str(root), project="new.hbp")
            for item in ORACLE[10:12]:
                expected = oracle(root, item)
                for part in expected["fragments"]:
                    fields = {field: part[field] for field in ("file", "line", "byteColumn")}
                    ask("resolve", snapshot=opened["snapshot"], **fields)
            ask("diagnostics", snapshot=opened["snapshot"])
    return transcript, str(root)


def replay_facts(historical, supplemental, variant):
    responses = historical
    base, overlay = responses[0]["snapshot"], responses[7]["snapshot"]
    assert base != overlay and responses[8]["snapshot"] == overlay and responses[9]["snapshot"] == base
    assert [row["name"] for row in responses[8]["occurrences"]] == ["SPARE"] * 2
    assert [row["name"] for row in responses[9]["occurrences"]] == ["WORKER"] * 2
    assert responses[1]["occurrences"][0]["emission"] == "unknown"
    assert responses[4]["totalKnown"] == 4 and responses[4]["truncated"] and responses[4]["nextCursor"]
    assert not responses[5]["truncated"]
    codes = {row["error"]["code"] for row in responses if not row["ok"]}
    assert {"expected_bytes", "overlap", "snapshot_mismatch", "cursor", "unknown_snapshot"} <= codes

    assert not supplemental[2]["valid"] and supplemental[3]["valid"]
    assert supplemental[2]["snapshot"] != supplemental[3]["snapshot"]
    assert any("E0020" in row["text"] for row in supplemental[2]["diagnostics"])
    public, static = supplemental[5], supplemental[7]
    assert public["source"] == static["source"] and public["snapshot"] != static["snapshot"]
    for row, profile, scope in ((public, "default", "public"), (static, "own-worker", "static")):
        assert row["profile"] == profile and row["coverage"]["committed"]
        assert row["occurrences"][0]["target"]["scope"] == scope
        assert row["occurrences"][0]["target"]["snapshot"] == row["snapshot"]
    emitted, = supplemental[9]["occurrences"]
    dead, = supplemental[11]["occurrences"]
    assert emitted["fragments"] != dead["fragments"] and dead["emission"] == "unknown"
    assert emitted["emission"] == ("native-use" if variant == "C" else "unknown")
    assert any("runtime reachability unknown" in text for text in supplemental[11]["limits"])
    warnings = supplemental[13]
    assert warnings["snapshot"] == supplemental[11]["snapshot"] and warnings["valid"]
    assert any("W0032" in row["text"] for row in warnings["diagnostics"])


def encoder_controls():
    # A negotiated value which changes must stay in its own reply. Preserve accented diagnostics.
    raw = [{"limits": ["limite inicial de uma sessão"], "diagnostics": ["ação\r\n"]},
           {"limits": ["limite diferente de outra análise"], "diagnostics": []}]
    header, packed = project(raw)
    assert "limits" not in header["invariants"] and recover(header, packed) == raw
    assert len(json_line(raw[0], dense=True)) == len(json_line(raw[0], dense=True).decode()) + 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="output of reproduce.sh")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    live_archive = [json.loads(line) for line in (work / "session.jsonl").read_text().splitlines()]
    checked = [json.loads(line) for line in (HERE / "results/session.jsonl").read_text().splitlines()]
    assert len(live_archive) == len(checked) == 19
    assert [r["response"]["ok"] for r in live_archive] == [r["response"]["ok"] for r in checked]
    baseline, recovered = byte_count(live_archive)
    records = {"historical_scenario_live": baseline}
    for variant in ("B", "C"):
        trace, warning_root = extra_session(work, variant)
        stats, supplemental = byte_count(trace)
        replay_facts(recovered, supplemental, variant)
        records[f"additional_{variant}"] = stats
        sample = work / f"review-{variant}.jsonl"
        archival = walk(trace, {warning_root: "@WARNING_ROOT"})
        sample.write_bytes(b"".join(json_line(row) for row in archival))
        canonicalize(sample, args.output / f"additional-{variant}.jsonl", work)
    assert recovered[4]["truncated"]
    encoder_controls()
    raw = sum(run["raw_total_bytes"] for run in records.values())
    compact = sum(run["compact_total_bytes"] for run in records.values())
    dense = sum(run["dense_response_bytes"] + run["request_bytes"] for run in records.values())
    total = dict(raw_total_bytes=raw, dense_only_total_bytes=dense, compact_total_bytes=compact,
                 saved_bytes=raw - compact, saved_percent=round(100 * (raw - compact) / raw, 2),
                 saved_vs_dense_bytes=dense - compact)
    put(args.output, "compact", dict(scenarios=records, total=total))
    print(json.dumps(total))


if __name__ == "__main__":
    main()
