"""Run the published oracles against the optimized observer."""
import importlib.util
import json
from pathlib import Path
import sys
from time import perf_counter

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[2]
PREVIOUS = LAB.parent / "19-project-intelligence"
sys.path.insert(0, str(PREVIOUS))
import test_project

spec = importlib.util.spec_from_file_location("hbci_build", LAB / "hbci_runtime/build.py")
current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(current)
test_project.build = lambda area: current.build(area, ROOT)

area = Path(sys.argv[1]).resolve()
test_project.scenario(area)
evidence = json.loads((area / "evidence.json").read_text())
started = perf_counter()
before = test_project.query(area, "core", "rtl-gc3", "uses", name="hb_ColorIndex",
                            unit=ROOT / "src/rtl/alert.prg")
assert before["observed"] == 2, before
wire = json.dumps(before, ensure_ascii=False, sort_keys=True) + "\n"
comparison = dict(query="uses --unit src/rtl/alert.prg --name hb_ColorIndex",
                  observed=before["observed"], bytes=len(wire.encode()),
                  query_ms=round((perf_counter() - started) * 1000, 3))
print(json.dumps(dict(parity=evidence["parity"], history=evidence["history"],
                      scale=evidence["scale"]["index"], comparison=comparison), ensure_ascii=False, indent=2))
