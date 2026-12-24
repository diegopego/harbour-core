"""Present Spike 03 JSONL replies in a local shell session."""
import argparse
from collections import OrderedDict
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PACKAGED = (HERE / "query.py").is_file()
CLIENT = HERE / "query.py" if PACKAGED else HERE.parent / "spike-03/query.py"
DEFAULT_WORK = HERE.parent / "runtime" if PACKAGED else HERE / "runtime"
OMIT = {"hrb", "eventBytes", "options", "includes", "compilerRevision", "encoding", "schema"}
EXTRA = {"syntax", "evidence", "node", "occurrence"}


def line(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode()


class Presentation:
    """Keep readable facts inline and retain a bounded window of full replies."""

    def __init__(self, prefix=None):
        self.prefix = prefix or secrets.token_hex(4)
        self.count = 0
        self.saved = OrderedDict()

    def show(self, response):
        if response.get("released"):
            for handle, row in list(self.saved.items()):
                if row["snapshot"] == response["snapshot"]:
                    del self.saved[handle]
        summary = {key: value for key, value in response.items() if key not in OMIT}
        if "occurrences" in response:
            summary["occurrences"] = [
                {key: value for key, value in row.items() if key not in EXTRA}
                for row in response["occurrences"]
            ]
        if summary != response:
            self.count += 1
            handle = f"{self.prefix}-{self.count}"
            self.saved[handle] = response
            if len(self.saved) > 64:
                self.saved.popitem(last=False)
            summary["details"] = handle
        return summary

    def detail(self, req):
        handle = req.get("handle")
        raw = self.saved.get(handle) if isinstance(handle, str) else None
        if raw is None:
            code = "expired_detail"
        elif raw["snapshot"] != req.get("snapshot"):
            code = "snapshot_mismatch"
        else:
            return dict(id=req.get("id"), ok=True, response=raw)
        return dict(id=req.get("id"), ok=False, error=dict(code=code))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default_work = DEFAULT_WORK if PACKAGED else os.environ.get("HB_SPIKE03_WORK", DEFAULT_WORK)
    parser.add_argument("--work", type=Path, default=default_work)
    parser.add_argument("--format", choices=("full", "compact"), default="compact")
    args = parser.parse_args()
    view = Presentation()
    sys.path.insert(0, str(CLIENT.parent))
    import query

    work = query.configure(args.work)
    with TemporaryDirectory(prefix="spike04-session-") as temp:
        storage = Path(temp)
        syntax = storage / "syntax"
        syntax.mkdir()
        (syntax / "bindings").symlink_to(work / "syntax/bindings")
        resolve_trace = query.trace

        def private_trace(_work, *args, **kwargs):
            return resolve_trace(syntax, *args, **kwargs)

        query.trace = private_trace
        session = query.Session(work, storage)
        for request in sys.stdin.buffer:
            try:
                req = json.loads(request, parse_float=query.finite_float,
                                 parse_constant=query.reject_constant)
            except ValueError:
                req = None
            if isinstance(req, dict) and req.get("op") == "detail":
                output = line(view.detail(req))
            else:
                response = session.line(request)
                if args.format == "compact":
                    output = line(view.show(response))
                else:
                    output = (json.dumps(response, ensure_ascii=True, allow_nan=False) + "\n").encode()
            sys.stdout.buffer.write(output)
            sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
