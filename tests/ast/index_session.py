"""JSONL session for trusted self-contained HBP projects. One writer, fixed tools."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from routine_preview import ScanCache, build, plan_copy, prepare, scan


class IndexSession:
    def __init__(self, tools, project, scratch):
        self.tools = tools
        self.project = project.resolve(strict=True)
        self.folder = scratch.resolve() / "project"
        if self.folder.is_relative_to(self.project.parent) or self.folder.exists():
            raise ValueError("expected a fresh scratch directory outside the project")
        self.cache = ScanCache()
        self.generation = 0
        self.ready = False

    def refresh(self):
        self.ready = False
        if self.folder.exists():
            shutil.rmtree(self.folder)
        profile = prepare(self.project, self.folder)
        staged = self.cache.fork()
        state = scan(self.tools, self.folder, profile, staged)
        index = defaultdict(list)
        for site, owner, role, name, status, targets in state[0]:
            index[name].append(dict(site=site, module=owner, role=role, status=status, targets=targets))
        self.cache, self.index = staged, index
        self.generation += 1
        self.ready = True
        return profile, state

    def request(self, req):
        if not isinstance(req, dict):
            raise ValueError("expected a JSON object")
        op = req.get("op")
        if op == "preview":
            if not all(isinstance(req.get(key), str) and req[key] for key in ("module", "old", "new")):
                raise ValueError("expected module, old and new strings")
        if op == "find":
            if not isinstance(req.get("name"), str) or type(req.get("generation")) is not int:
                raise ValueError("expected a name and integer generation")
            if not self.ready or req.get("generation") != self.generation:
                raise ValueError("refresh required or generation mismatch")
            return dict(generation=self.generation, rows=self.index.get(req["name"].upper(), []))
        if op not in ("refresh", "preview"):
            raise ValueError("expected refresh, find or preview")
        # A preview always starts from a fresh copy. Hypothetical edits never
        # enter the committed index, even if the second compilation fails.
        profile, state = self.refresh()
        result = dict(generation=self.generation, rebuilt=self.cache.rebuilt)
        if op == "preview":
            trial = self.cache.fork()
            result["plan"] = plan_copy(self.tools, self.folder, profile, state, trial,
                                       req["module"], req["old"], req["new"])
        return result


def serve(session, requests):
    for line in requests:
        try:
            response = session.request(json.loads(line))
        except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
            response = dict(error=str(error), generation=session.generation, ready=session.ready)
        print(json.dumps(response, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        tools = Path(temp)
        build(tools)
        serve(IndexSession(tools, args.project, tools), sys.stdin)
