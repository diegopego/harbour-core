"""Generate nested directives as input. Only the Harbour PP interprets them."""
from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile

spike = Path(sys.argv[2]).resolve() / "bin/linux/gcc/harbour"
control = Path(sys.argv[1]).resolve()
assert not spike.samefile(control)


def chain(prefix, value):
    c, d, t, via, *outer = prefix
    rule = (rf"#{c}command FACTORY <!cmd!> => #{d}command <cmd> \<!fn!> => "
            rf"#{t}translate RUN( \\\<arg> ) => \<fn>( \\\<arg>, {value} )")
    calls = ["FACTORY INSTALL", "INSTALL Show", "VIA( 42 )", "VIA( 99 )"]
    for i, x in enumerate(outer):
        # One quoting layer for each literal backslash and opening marker.
        quoted = rule.replace("\\", "\\\\").replace("<", "\\<")
        rule = f"#{x}command LEVEL{i} => {quoted}"
        calls.insert(0, f"LEVEL{i}")
    return "\n".join([rule, f"#{via}translate VIA( <x> ) => RUN( <x> )",
                      "PROCEDURE Main()", *calls, "RETURN", ""])


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for value, numbers in (("__LINE__", (9, 10)), ("__COUNTER__", (0, 1))):
        reference = None
        for prefix in product(("", "x"), repeat=7):
            (folder / "case.prg").write_text(chain(prefix, value))
            outputs = []
            for compiler in ([control, spike] if value == "__LINE__" else [spike]):
                subprocess.run([compiler, "case.prg", "-n", "-gh", "-p", "-p+", "-q0"],
                               cwd=folder, check=True)
                result = (folder / "case.ppo").read_text().splitlines()
                assert result[-3:] == [f"Show( 42, {numbers[0]} )",
                                       f"Show( 99, {numbers[1]} )", "RETURN"], prefix
                trace = (folder / "case.ppt").read_text()
                assert f"#{prefix[2]}translate RUN( <arg> ) => Show( <arg>, {value} )" in trace
                outputs.append((folder / "case.hrb").read_bytes())
            if reference is None:
                reference = outputs[0]
            assert all(data == reference for data in outputs), prefix
        print("OK", value, "128 mixed command/translation chains, identical HRBs within profile")
