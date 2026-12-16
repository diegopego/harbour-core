"""Opt-in compiler diagnostics after preprocessing. Run in a disposable folder."""
from pathlib import Path
import subprocess
import sys
import tempfile

compiler = Path(sys.argv[2]) / "harbour"


def compile_source(text, flags=("-knp",), errors=(), extra=(), warn=False):
    (work / "sample.prg").write_text(text)
    target = work / "sample.hrb"
    if target.exists():
        target.unlink()
    result = subprocess.run([compiler, "sample.prg", *extra, "-n", "-gh", "-q0", *flags],
                            cwd=work, capture_output=True, text=True, timeout=15)
    output = result.stdout + result.stderr
    if ("W0035" in output) != warn:
        raise RuntimeError(("unexpected migration diagnostics", text, flags, output))
    if errors:
        if not result.returncode or target.exists() or not all(e in output for e in errors):
            raise RuntimeError((text, flags, errors, result.returncode, output))
    elif result.returncode or not target.exists():
        raise RuntimeError((text, flags, output))
    else:
        return target.read_bytes()


def module(statement):
    return "PROCEDURE Sample( c, b, o )\n   " + statement + "\n   RETURN\n"


with tempfile.TemporaryDirectory(dir=sys.argv[1]) as folder:
    work = Path(folder)
    allow = "#pragma ALLOWDYNAMIC(ON)\n"
    private = "#pragma ALLOWPRIVATE(ON)\n"
    dynamic = module("Do( c )")
    decl = module("PRIVATE x\n   ? m->x").replace(" c, b, o ", "")
    for stmt in ('Eval( b )', 'Eval( {|| 42 } )', 'Eval( @Foo(), 7 )', 'Eval( "Foo", 7 )',
                 'b:eVaL( 7 )', 'b:Exec( 7 )', '? b:Eval', '::Eval( 7 )',
                 'WITH OBJECT o\n      :Eval( 7 )\n   END WITH',
                 'AEval( { 1 }, b )', 'dbEval( b )', 'hb_HEval( {=>}, b )',
                 'hb_waEval( 1, b )', 'hb_MLEval( c, b )', 'hb_mutexEval( o, b )',
                 'hb_execMsg( c, o )', 'hb_forNext( 1, 2, b )',
                 'Do( {|| 42 } )', 'Do( @Foo() )', 'hb_ExecFromArray( {|| 1 }, {} )',
                 'hb_threadStart( 0, {|| 1 } )', 'hb_threadStart( @Foo() )',
                 'hb_inetPeriodCallback( o, {|| 1 } )', 'Do( c )', 'hb_ExecFromArray( { c, 7 } )', 'hb_macroBlock( c )',
                 'Eval( __dynsN2Sym( c ), 7 )', '__objSendMsg( o, c )',
                 '? Type( "Eval(b)" )', '? Type( c )', '? Type( "x->(Eval(b))" )', 'hb_threadStart( 0, 0, c )',
                 'hb_compileFromBuf( c )', 'hb_compileBuf( c )', 'hb_compile( c )',
                 'Eval( @hb_compileFromBuf(), c )', 'hb_threadStart( "F" )', 'hb_hrbRun( c )', 'hb_hrbDo( c )',
                 'hb_hrbLoad( c )', 'hb_hrbGetFunSym( o, c )', 'hb_libLoad( c )',
                 'hb_libGetFunSym( o, c )', 'hb_dynCall( c )', '__dbgSendMsg( 0, o, c )',
                 'hb_inetPeriodCallback( o, { c } )', 'Eval( @Do(), c )',
                 'Eval( @hb_macroBlock(), c )', 'Eval( @__dynsN2Sym(), c )',
                 '? &( c )', '? &c.( 7 )', '? Eval( {|| &c } )',
                 '? o:&c.( 7 )', '? "&unknown."', 'Do( "Foo" )'):
        source = module(stmt)
        compile_source(source, errors=("E0079",))
        assert compile_source(source, ("-kn1", "-w0"), warn=True) == compile_source(source, ())
        assert compile_source(allow + source) == compile_source(allow + source, ())
        compile_source(source, ("-kp",))
    for stmt in ('? Type( "x" )', '? Type( "m->x" )', '? Type( "db->x" )',
                 'ValType( b )', 'hb_inetPeriodCallback( o )', 'o:Do( c )',
                 '? "Eval( c )"', '? m->x', 'b := {|x| x * 2 }', 'Foo( c )'):
        source = module(stmt)
        assert compile_source(source) == compile_source(source, ())
    compile_source(module('? "&unknown."'), ("-kn", "-km"))
    # std.ch expands statement TYPE into __TypeFile, not the Type() function.
    compile_source(module('Type( "Eval(b)" )'))
    compile_source(decl, ("-w3", "-es2"))
    compile_source(decl.replace("PRIVATE x", "PRIVATE x := 1"), ("-w3", "-es2"), ("W0002",))
    compile_source(module("? x").replace(" c, b, o ", ""), ("-w3", "-es2"), ("W0001",))
    compile_source(module('Eval( @__mvPrivate(), "v" )'), errors=("E0080",))
    compile_source(decl, errors=("E0080",))
    compile_source(module("PRIVATE y := 1"), errors=("E0080",))
    compile_source(private + decl)
    compile_source(allow + decl, errors=("E0080",))
    compile_source(private + dynamic, errors=("E0079",))
    compile_source(private + module("Eval( b )"), errors=("E0079",))
    compile_source(module("Foo( @Eval() )"), errors=("E0079",))
    compile_source(allow + private + module("PRIVATE x\n   Do( c )"))
    compile_source(dynamic, ("-kn", "-kn-"))
    compile_source(dynamic, ("-kn2", "-kn0"))
    compile_source(dynamic, ("-kn0", "-kn2"), ("E0079",))
    compile_source(dynamic, ("-kn3",), ("F0035",))
    compile_source(dynamic, ("-kn1p", "-es2"), ("W0035",), warn=True)
    compile_source(dynamic, ("-kn1p", "-es0"), warn=True)
    compile_source(decl, ("-kn1p",), ("E0080",))
    compile_source(allow + dynamic, ("-kn1", "-es2"))
    compile_source(module("Foo( b )"), ("-kn1", "-es2"))
    compile_source(decl, ("-kp", "-kp-"))
    compile_source(allow + "#pragma ALLOWDYNAMIC(OFF)\n" + dynamic, errors=("E0079",))
    compile_source("#ifdef NO_OPT_IN\n" + allow + "#endif\n" + dynamic, errors=("E0079",))
    compile_source(module(allow + "   Do( c )"), errors=("E0024",))
    (work / "nested.ch").write_text('#xcommand INVOKE <fn> => Do( <"fn"> )\n')
    (work / "outer.ch").write_text('#include "nested.ch"\n')
    header = '#include "outer.ch"\n'
    use = header + module("INVOKE Foo")
    compile_source(header + module("Foo( b )"))
    compile_source(use, errors=("E0079", "sample.prg(3)"))
    compile_source(allow + use)
    compile_source(use, ("-kn1",), warn=True)
    (work / "nested.ch").write_text('#xcommand APPLY <b> => Eval( <b>, 7 )\n')
    compile_source(header + module("APPLY b"), errors=("E0079", "sample.prg(3)"))
    compile_source(allow + header + module("APPLY b"))
    (work / "nested.ch").write_text(allow)
    compile_source(header + dynamic, errors=("E0024", "E0079"))
    (work / "nested.ch").write_text(private)
    compile_source(header + decl, errors=("E0024", "E0080"))
    (work / "other.prg").write_text("PROCEDURE Other()\n   PRIVATE v\n   Do( m->v )\n   RETURN\n")
    compile_source(allow + private + module("DO other"), errors=("other.prg", "E0079", "E0080"))

    # hbmk2 uses the embedded compiler. Verify the same policy across two PRGs.
    (work / "main.prg").write_text("""PROCEDURE Main()
   OutStd( Invoke( "DoubleIt", 7 ), hb_eol() )
   RETURN
FUNCTION DoubleIt( n )
   RETURN n * 2
""")
    bridge = "FUNCTION Invoke( cName, n )\n   RETURN Do( cName, n )\n"
    for opt_in, name in ((True, "allowed"), (False, "denied")):
        (work / "bridge.prg").write_text((allow if opt_in else "") + bridge)
        proc = subprocess.run([compiler.with_name("hbmk2"), "main.prg", "bridge.prg",
                               "-knp", "-gtstd", "-quiet", "-q0", "-o" + name],
                              cwd=work, capture_output=True, timeout=30)
        if opt_in:
            proc.check_returncode()
            assert subprocess.check_output([work / name], cwd=work, timeout=10).strip() == b"14"
        else:
            assert proc.returncode and b"E0079" in proc.stdout + proc.stderr
            assert not (work / name).exists()
print("OK compiler policy: dynamic calls, PRIVATE, header expansion and module isolation")
