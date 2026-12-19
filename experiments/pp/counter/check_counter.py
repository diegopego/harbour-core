"""Local DYNVAL spike. Arguments are the control executable and patched tree."""
from pathlib import Path
import subprocess
import sys
import tempfile

spike = Path(sys.argv[2]).resolve() / "bin/linux/gcc/harbour"
control = Path(sys.argv[1]).resolve()
assert not spike.samefile(control)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "both.clp").write_text("demo.prg\nother.prg\n")
    (root / "outer.ch").write_text('#include "inner.ch"\n')
    (root / "inner.ch").write_text("OutStd( __COUNTER__ )\n")
    (root / "demo.prg").write_text("""PROCEDURE Main()
OutStd( __COUNTER__, __COUNTER__ )
#include "outer.ch"
#ifdef NEVER
OutStd( __COUNTER__ )
#endif
#xcommand TWICE <n> => OutStd( <n>, <n> )
TWICE __COUNTER__
#xcommand PAIR => OutStd( __COUNTER__, __COUNTER__ )
PAIR
#xcommand DROP <n> => OutStd( "gone" )
DROP __COUNTER__
OutStd( __COUNTER__ )
RETURN
""")
    (root / "other.prg").write_text("PROCEDURE Other()\nOutStd( __COUNTER__ )\nRETURN\n")

    def compile_pair(compiler, *flags):
        subprocess.run([compiler, "@both.clp", "-n", "-gh", "-q0", *flags], cwd=root, check=True)
        return (root / "both.hrb").read_bytes()

    expected = compile_pair(spike, "-p", "-p+")
    trace = (root / "demo.ppt").read_text()
    assert ">TWICE 3<" in trace and ">DROP 6<" in trace
    assert "OutStd( 0 )" in (root / "other.ppo").read_text()
    assert compile_pair(spike) == expected
    # Keep file and line positions so the control emits the same line opcodes.
    (root / "inner.ch").write_text("OutStd( 2 )\n")
    (root / "demo.prg").write_text("""PROCEDURE Main()
OutStd( 0, 1 )
#include "outer.ch"




OutStd( 3, 3 )

OutStd( 4, 5 )

OutStd( "gone" )
OutStd( 7 )
RETURN
""")
    (root / "other.prg").write_text("PROCEDURE Other()\nOutStd( 0 )\nRETURN\n")
    assert compile_pair(control) == expected
    print("OK expansion order, nested include, inactive branch, module reset and literal HRB")

    (root / "order.prg").write_text("""#xcommand PAIR => OutStd( __COUNTER__, __COUNTER__ )
PROCEDURE Main()
PAIR ; OutStd( __COUNTER__ )
OutStd( __COUNTER__, ;
        __COUNTER__ )
RETURN
""")
    subprocess.run([spike, "order.prg", "-n", "-gh", "-q0", "-p", "-p+"], cwd=root, check=True)
    trace = (root / "order.ppt").read_text()
    assert trace.index("#define >0<") < trace.index(">PAIR<") < trace.index("#define >1<")
    output = " ".join((root / "order.ppo").read_text().split())
    assert "OutStd( 1, 2 ) ; OutStd( 0 ) OutStd( 3, 4 )" in output
    print("OK definition beyond separator before command expansion, continued line")

    # ROUTE and VIA produce identical tokens in different substitution phases.
    (root / "nested.prg").write_text("""#define NOW __COUNTER__
#xtranslate INDIRECT => NOW
#xcommand TWICE <n> => OutStd( <n>, <n> )
#xcommand LATE => OutStd( INDIRECT, INDIRECT )
#xcommand VIA => TWICE INDIRECT
#xcommand OUTER => VIA
#xtranslate ROUTE => TWICE INDIRECT
#xcommand DIRECT => TWICE __COUNTER__
PROCEDURE Main()
TWICE INDIRECT
LATE
OUTER
ROUTE
DIRECT
RETURN
""")
    subprocess.run([spike, "nested.prg", "-n", "-gh", "-q0", "-p", "-p+"], cwd=root, check=True)
    trace = (root / "nested.ppt").read_text()
    assert "#xcommand >TWICE INDIRECT<" in trace and "#xtranslate >TWICE INDIRECT<" in trace
    assert ">TWICE 5<" in trace and ">TWICE __COUNTER__<" in trace
    output = (root / "nested.ppo").read_text().splitlines()
    assert [line for line in output if line.startswith("OutStd")] == [
        "OutStd( 0, 0 )", "OutStd( 1, 2 )", "OutStd( 3, 4 )",
        "OutStd( 5, 5 )", "OutStd( 6, 7 )"]
    print("OK indirect counter expansion through commands vs translations")

    phase = (Path(sys.argv[2]).resolve() / "tests/ast/contador/fase.prg").read_text()
    (root / "fase.prg").write_text(phase.replace("#define ALVO 42", "#define ALVO __COUNTER__"))
    (root / "save.prg").write_text("""#define SAVED 99
#xcommand GRAVAR <n> => #undef SAVED ; #define SAVED <n>
#xcommand IMEDIATO => GRAVAR __COUNTER__
#xcommand ADIADO => ; GRAVAR __COUNTER__
PROCEDURE Main()
IMEDIATO
OutStd( SAVED, SAVED )
ADIADO
OutStd( SAVED, SAVED )
OutStd( __COUNTER__ )
RETURN
""")
    subprocess.run([spike, "fase.prg", "save.prg", "-n", "-gh", "-q0", "-p", "-p+"],
                   cwd=root, check=True)
    phase = (root / "fase.ppo").read_text()
    assert 'OutStd( "ALVO",' in phase and 'OutStd( "0",' in phase
    trace = (root / "save.ppt").read_text()
    assert "#define SAVED __COUNTER__<" in trace and "#define SAVED 2<" in trace
    output = (root / "save.ppo").read_text().splitlines()
    assert [line for line in output if line.startswith("OutStd")] == [
        "OutStd( 0, 1 )", "OutStd( 2, 2 )", "OutStd( 3 )"]
    print("OK indirect directives store either a dynamic name or an expanded literal")
