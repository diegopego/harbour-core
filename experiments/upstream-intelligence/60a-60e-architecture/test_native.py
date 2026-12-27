"""Check native facts, isolated contexts, diagnostics and product bytes."""
from pathlib import Path
import json
import os
import subprocess
import sys

from facts import read_facts, calls, reaching

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
FIXTURES = LAB.parent / "56-60-values/fixtures"


def test(area, native, reference):
    area.mkdir()
    inputs = [FIXTURES / "controls.prg", FIXTURES / "middle.prg", ROOT / "src/rtl/alert.prg"]
    observations = {}
    for source in inputs:
        target = area / (source.stem + ".c")
        observation = target.with_suffix(".c.hbci8b")
        records = []
        for executable, enabled in [(reference, False), (native, False), (native, True)]:
            env = {k: v for k, v in os.environ.items() if k != "HBCI8B"}
            if enabled:
                env["HBCI8B"] = "1"
            proc = subprocess.run([executable, source, "-n2", "-q", "-i" + str(ROOT / "include"),
                                   "-o" + str(target)], env=env, capture_output=True, timeout=15, check=True)
            records.append((target.read_bytes(), proc.stdout, proc.stderr))
            assert observation.exists() == enabled
        assert records[0] == records[1] == records[2], source
        observations[source.stem] = read_facts(observation)
    controls = observations["controls"]
    writes = [off for kind, off, _, _ in controls["functions"]["OVERWRITE:0"]["events"] if kind == "W"]
    assert len(writes) == 2 and reaching(controls, "OVERWRITE:0")[0][2] == writes[-1], controls
    independent = [row for row in calls(controls) if row["function"] == "INDEPENDENT:0"]
    assert len(independent) == 2 and all(row["static"] and row["local"] for row in independent), independent
    assert len({row["offset"] for row in independent}) == 2
    events = controls["functions"]["INDEPENDENT:0"]["events"]
    literals = {off: value for kind, off, value, _ in events if kind == "L"}
    actuals = {off: literals[origin] for kind, off, ordinal, origin in events
               if kind == "A" and ordinal == 1}
    assert [actuals[row["offset"]] for row in independent] == [10, 20]
    repeated = [row["offset"] for row in calls(controls) if row["function"] == "REPEATED:0"]
    assert len(repeated) == len(set(repeated)) == 4
    bad = area / "bad.prg"
    bad.write_text("FUNCTION Broken(\n")
    output = area / "bad.c"
    failures = []
    for executable, enabled in [(reference, "0"), (native, "0"), (native, "1")]:
        env = {k: v for k, v in os.environ.items() if k != "HBCI8B"}
        if enabled == "1":
            env["HBCI8B"] = enabled
        result = subprocess.run([executable, bad, "-n2", "-q", "-o" + str(output)],
                                env=env, capture_output=True, timeout=15)
        assert result.returncode != 0 and not output.with_suffix(".c.hbci8b").exists()
        failures.append((result.returncode, result.stdout, result.stderr))
    assert failures[0] == failures[1] == failures[2]
    subprocess.run([native, inputs[0], inputs[1], "-n2", "-q", "-o" + str(area) + "/"],
                   capture_output=True, env=dict(os.environ, HBCI8B="1"), check=True, timeout=15)
    for name in ("controls", "middle"):
        assert read_facts(area / (name + ".c.hbci8b")) == observations[name]
    return {"product_and_diagnostics_equal": list(observations), "failure_equal": True,
            "two_units_one_process": True, "overwrite_writes": writes,
            "overwrite_reaching": reaching(controls, "OVERWRITE:0"), "independent_calls": independent,
            "literal_per_call_offset": actuals, "nested_and_ch_call_offsets": repeated,
            "stats": {key: data["stats"] for key, data in observations.items()},
            "alert_calls_before_boundary": list(calls(observations["alert"]))}


if __name__ == "__main__":
    print(json.dumps(test(*(Path(arg).resolve() for arg in sys.argv[1:])), indent=2))
