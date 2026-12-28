"""Exercise the historical binding block against the published producer outputs."""
import json
from pathlib import Path
import subprocess
import tempfile

history = Path(__file__).resolve().parent.parent / "86-90-explicit-types"
bindings = json.loads((history / "results/bindings.json").read_text())
block = (history / "bindings.sh").read_text().split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
with tempfile.TemporaryDirectory(prefix="hbci-history-", dir="/tmp") as directory:
    area = Path(directory)
    for name, payload in bindings["producer_outputs"].items():
        if name == "explain":
            for row in payload["rows"]:
                row["provenance"] = row.pop("producer")
        (area / f"{name}.json").write_text(json.dumps(payload))
    metadata = area / "metadata"
    for changes in ({}, {"name": "DOES_NOT_EXIST"}, {"scope": "WRONG"},
                    {"declared": "CHARACTER"},
                    {"name": "DOES_NOT_EXIST", "scope": "WRONG", "declared": "CHARACTER"}):
        original = json.loads((history / "annotations.json").read_text())
        original["targets"][0].update(changes)
        metadata.write_text(json.dumps(original))
        observed = json.loads(subprocess.check_output(
            ["python3", "-c", block, metadata, history / "fixtures/catalog.prg", area]))
        row = observed["local_bindings"][0]
        assert row["official_target"] == bindings["local_bindings"][0]["official_target"]
        assert row["operator_declaration"] == original["targets"][0]
        print(json.dumps({"changes": changes, "accepted_target": row["official_target"]["id"]}))

# Execute the actual historical expression without rerunning compilation.
import ast

tree = ast.parse((history / "supplements.py").read_text())
expression, = [keyword.value for node in ast.walk(tree) if isinstance(node, ast.Call)
               for keyword in node.keywords if keyword.arg == "promotion"]
code = compile(ast.Expression(expression), "supplements.py", "eval")
cases = json.loads((history / "results/matrix.json").read_text())["cases"]
for label in ("header-true-origin", "header-claimed-physical"):
    for facts in ("header-true-origin", "header-claimed-physical"):
        row = cases[facts]
        output = eval(code, {"name": label, "query": row["request"], "result": row["decision"]})
        assert output == cases[label]["promotion"]
        print(json.dumps({"label": label, "facts_from": facts, "promotion": output,
                          "producer_attestation": "indeterminado"}))

# The historical command accepts a changed matrix even with no Harbour source.
with tempfile.TemporaryDirectory(prefix="hbci-history-reader-", dir="/tmp") as directory:
    fake = {"snapshot": "unreviewed", "producer": "historical", "cases": {
        "volatile": {"promotion": "DELIBERATELY_WRONG"}
    }}
    (Path(directory) / "matrix.json").write_text(json.dumps(fake))
    answer = json.loads(subprocess.check_output(
        ["python3", history / "evidence", directory, "matrix.json", "volatile"]))
    assert answer["promotion"] == fake["cases"]["volatile"]["promotion"]
    print(json.dumps({"historical_reader": answer["promotion"]}))
