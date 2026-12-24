"""Verify a recorded shell session against the live JSONL command."""
import argparse
import json
from pathlib import Path
import re

from test_query import client

HERE = Path(__file__).resolve().parent


def walk(value, adapt):
    if isinstance(value, str):
        for source, target in adapt.items():
            value = value.replace(source, target)
    elif isinstance(value, list):
        value = [walk(item, adapt) for item in value]
    elif isinstance(value, dict):
        value = {key: walk(item, adapt) for key, item in value.items()}
    return value


def canonicalize(source, destination, work):
    text = source.read_text()
    match = re.search(r'([0-9a-f]{12})-S0', text)
    if not match:
        raise ValueError("expected a recorded snapshot")
    text = text.replace(match[1] + "-S", "@S").replace(str(work), "@WORK")
    destination.write_text(text)


def replay(work, sample):
    rewrite = {"@WORK": str(work)}
    cursors = {}
    with client(work) as (ask, _):
        for line in sample.read_text().splitlines():
            entry = json.loads(line)
            expected = entry["response"]
            req = entry["request"]
            if isinstance(req, str):
                answer = ask(invalid=req.encode(), ok=expected["ok"])
            else:
                # A continuation token contains a session-local digest of its declaration anchor.
                adapted = walk(req, rewrite)
                if req.get("cursor") in cursors:
                    adapted["cursor"] = cursors[req["cursor"]]
                adapted.pop("id")
                answer = ask(ok=expected["ok"], **adapted)
            if isinstance(req, dict) and req["op"] in ("open", "update") and answer["ok"]:
                rewrite[expected["snapshot"]] = answer["snapshot"]
            if expected.get("nextCursor"):
                cursors[expected["nextCursor"]] = answer["nextCursor"]
            assert walk(expected, cursors | rewrite) == answer, (req, expected, answer)
    print(f"Replay JSONL OK ({len(sample.read_text().splitlines())} requisições)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--sample", type=Path, default=HERE / "results/session.jsonl")
    parser.add_argument("--recorded", type=Path, help="canonicalize a new transcript before replay")
    args = parser.parse_args()
    work = args.work.resolve()
    if args.recorded:
        canonicalize(args.recorded, args.sample, work)
    replay(work, args.sample)
