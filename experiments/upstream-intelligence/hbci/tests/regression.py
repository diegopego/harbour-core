"""Run the Marco 20 operational oracle against the permanent installer."""
import importlib.util
import json
from pathlib import Path
import sys

TOOL = Path(__file__).resolve().parents[1]
OLD = TOOL.parent / "20-operational-tooling"
spec = importlib.util.spec_from_file_location("operational", OLD / "tests/test_operational.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


class Sources:
    def __truediv__(self, path):
        return (TOOL if path == "install.py" else OLD) / path


oracle.LAB = Sources()
print(json.dumps(oracle.scenario(Path(sys.argv[1]).resolve(), True), ensure_ascii=False))
