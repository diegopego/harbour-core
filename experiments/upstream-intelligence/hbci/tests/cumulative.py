"""Replay exactly the historical parity recipes with both observers."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
OLD = TOOL.parent / "20-operational-tooling"
sys.path.insert(0, str(TOOL.parent / "19-project-intelligence"))
import test_project
from transport import decode as historical_decode


def load_build(name, folder):
    spec = importlib.util.spec_from_file_location(name, folder / "hbci_runtime/build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


historical_build = load_build("historical_build", OLD)
current_build = load_build("current_build", TOOL)
test_project.build = lambda path: historical_build.build(path, CORE)

area = Path(sys.argv[1]).resolve()
current = current_build.build(area / "current", CORE)
oracle = test_project.test_live
original = oracle.parity
pairs = {}
historical_manifest = {}


spec = importlib.util.spec_from_file_location("current_transport", TOOL / "hbci_runtime/transport.py")
current_transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(current_transport)


def lexical_projection(decoder, stream, recipe):
    raw = stream.read_bytes()
    run = raw.split(b"\n", 1)[0].split(b"\t")[2].decode()
    result = decoder(raw, run, recipe, 0)
    declarations = result["declarations"]

    def point(row):
        return (row["file"], row["line"], row["column"], row["name"])

    return dict(declarations=sorted((*point(row), row["category"], row["owner"])
                                    for row in declarations.values()),
                references=sorted((*point(row), row["access"], point(declarations[row["identity"]]))
                                  for row in result["references"]),
                captures=sorted((point(declarations[row["target"]]), row["slot"], row["emitted_slot"])
                                for row in result["captures"]))


def replay(area, build, recipe, name, status=0, parity_root=None):
    historical_manifest.update(build)
    baseline = original(area, build, recipe, name, status, parity_root)
    tested = original(area, current, recipe, name, status, area / "current-products")
    for key in ("status", "stdout", "stderr", "products"):
        assert baseline[key] == tested[key], (name, key, baseline[key], tested[key])
    lexical = None
    if not status:
        first = lexical_projection(historical_decode, (parity_root or area / "parity") / (name + ".tsv"), recipe)
        second = lexical_projection(current_transport.decode, area / "current-products" / (name + ".tsv"), recipe)
        assert first == second, (name, first, second)
        canonical = json.dumps(second, sort_keys=True).replace(str(area), "$AREA").replace(str(CORE), "$CORE")
        lexical = dict(counts={key: len(rows) for key, rows in second.items()},
                       sha256=hashlib.sha256(canonical.encode()).hexdigest())
    assert name not in pairs
    pairs[name] = dict(status=status, source=recipe["unit"], mode=recipe["mode"],
                       products=tested["products"], lexical=lexical, historical_ms=baseline["compile_ms"],
                       current_ms=tested["compile_ms"])
    return baseline


oracle.parity = replay
test_project.scenario(area)
assert len(pairs) == 18, sorted(pairs)
answer = dict(historical=dict(build=historical_manifest, semantic_oracles="Marco 20"),
              current=dict(build=current, acceptance="paridade e projeção léxica das mesmas receitas"),
              recipes=pairs)
print(json.dumps(answer, ensure_ascii=False, indent=2).replace(str(area), "$AREA")
      .replace(str(CORE), "$CORE"))
