"""Transport from one isolated process or the reviewed ELF coordinator."""
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hbci/hbci_runtime"))
from dispatch import validate


def envelope(trace, binding, kind):
    scope = dict(binding=binding, kind=kind, session=trace["session"], artifact=trace["artifact"],
                 inputs=trace["inputs"], thread=trace["thread"], version=1)
    events = [dict(scope=scope, seq=i, data=data) for i, data in enumerate(trace["events"], 1)]
    return dict(scope=scope, count=len(events), events=events)


def save(path, doc):
    raw = json.dumps(doc, separators=(",", ":")).encode()
    path.write_bytes(raw)
    return sha256(raw).hexdigest() + "@" + str(path)


def negatives(doc):
    binding = doc["scope"]["binding"]
    for key in ("session", "artifact", "thread", "inputs", "binding", "seq", "loss", "duplicate", "order"):
        bad = json.loads(json.dumps(doc))
        events = bad["events"]
        if key == "loss":
            events.pop()
        elif key == "duplicate":
            events[1] = events[0]
        elif key == "order":
            events.reverse()
        elif key == "seq":
            events[0]["seq"] = 0
        else:
            events[1]["scope"][key] = "foreign"
        try:
            validate(bad, binding)
        except ValueError:
            continue
        raise AssertionError(key)
    concurrent = json.loads(json.dumps(doc))
    concurrent["scope"]["thread"] = "MT"
    for event in concurrent["events"]:
        event["scope"]["thread"] = "MT"
    try:
        validate(concurrent, binding)
    except ValueError:
        return
    raise AssertionError("concurrency not refused")
