"""Exercise the real configuration fragment without SSL, sockets or worker threads."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from http_contract import PROJECT, ROOT, Unsupported, compile_probe, inspect, parse, require


def replace(text, old, new):
    require(text.count(old) == 1, old)
    return text.replace(old, new)


def runtime(work, source):
    # Only the hash initializer, validation loop and range guard, copied verbatim.
    start = source.index("   ::hConfig := {")
    end = source.index("\n   NEXT\n", start) + len("\n   NEXT\n")
    start_range = source.index('   IF ::hConfig[ "Port" ] <', end)
    end_range = source.index("\n   ENDIF\n", start_range) + len("\n   ENDIF\n")
    program = '''#include "hbclass.ch"
PROCEDURE Main()
   LOCAL s := Sample():New()
   OutStd( s:Run( { => } ), s:hConfig[ "BindAddress" ], hb_eol() )
   OutStd( s:Run( { "Port" => 8002 } ), s:hConfig[ "Port" ], hb_eol() )
   OutStd( s:Run( { "port" => 8002 } ), s:Run( { "Port" => "8002" } ), hb_eol() )
   OutStd( s:Run( { "Trace" => {|| NIL } } ), s:Run( { "Trace" => .F. } ), hb_eol() )
   OutStd( s:Run( { "Port" => 0 } ), s:Run( { "Port" => 1 } ), hb_eol() )
   OutStd( s:Run( { "Port" => 65535 } ), s:Run( { "Port" => 70000 } ), hb_eol() )
   RETURN
CREATE CLASS Sample
   VAR hConfig
   VAR cError
   METHOD Run( hConfig )
ENDCLASS
METHOD Run( hConfig ) CLASS Sample
   LOCAL xValue
''' + source[start:end] + source[start_range:end_range] + "   RETURN .T.\n"
    (work / "sample.prg").write_text(program)
    for mode in ("-gc0", "-gc3"):
        subprocess.run([ROOT / "bin/linux/gcc/hbmk2", "sample.prg", "-gtstd", "-quiet", "-q0", mode],
                       check=True, cwd=work, timeout=30)
        out = subprocess.check_output([work / "sample"], timeout=5, cwd=work).split()
        require(out == b".T. 0.0.0.0 .T. 8002 .F. .F. .T. .F. .F. .T. .T. .F.".split(), out)
        print(mode, *[x.decode() for x in out])


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    compile_probe(work)
    folder = work / "http"
    (folder / "tests").mkdir(parents=True)
    for file in ("core.prg", "tests/eshop.prg"):
        shutil.copy(PROJECT / file, folder / file)
    server = folder / "core.prg"
    example = folder / "tests/eshop.prg"
    original, client = server.read_text(), example.read_text()
    core = parse(work, folder, "core.prg")

    def run(tree, text):
        example.write_text(text)
        return inspect(tree, parse(work, folder, "tests/eshop.prg"))

    base = run(core, client)
    require(len(base["defaults"]) == 11 and len(base["supplied"]) == 10 and
            base["omitted"] == ["BindAddress"] and not base["diagnostics"], base)
    for group in ("defaults", "supplied"):
        for key, item in base[group].items():
            loc = item["source"]
            data = (folder / loc["file"]).read_bytes()
            require(data[loc["start"]:loc["end"]] == key.encode(), loc)
    print("OK 11 defaults, 10 supplied, 21 physical key spans")
    require(base["ranges"] == {"Port": [1, 65535]}, base["ranges"])
    for value in (0, 1, 65535, 70000):
        report = run(core, replace(client, "nPort := 8002", "nPort := " + str(value)))
        codes = [e["code"] for e in report["diagnostics"]]
        require(codes == ([] if 1 <= value <= 65535 else ["out-of-range"]), codes)
    server.write_text(replace(original, '> 65535', '> 8001'))
    changed = run(parse(work, folder, "core.prg"), client)
    require(changed["diagnostics"][0]["code"] == "out-of-range", changed)
    print("OK boundaries and changed upper limit")
    for old, new, expected in [
        ('"Port"', '"port"', "unknown-key"),
        ('nPort := 8002', 'nPort := "8002"', "wrong-type"),
        ('nPort := 8002', 'nPort := GetPort()', "unknown-type"),
        ('{| ... | QOut( ... ) }', '.F.', "wrong-type"),
        ('"Port"', '"ListenPort"', "unknown-key"),
    ]:
        errors = run(core, replace(client, old, new))["diagnostics"]
        require([e["code"] for e in errors] == [expected], errors)
        print("OK", expected, new)
    for old, new, expected in [
        ('"Port"', '"SSL"', "duplicate key"),
        ('"Port"', 'GetKey()', "dynamic key"),
        ('oServer:Run(', 'other:Run(', "unknown Run target"),
    ]:
        try:
            run(core, replace(client, old, new))
        except Unsupported as exc:
            require(str(exc).startswith(expected), exc)
        else:
            raise AssertionError(new)
        print("OK", expected)
    # A fresh option must be discovered without an analyzer-side schema change.
    server.write_text(replace(original, '::hConfig := { ;', '::hConfig := { "Extra" => 1, ;'))
    extended = parse(work, folder, "core.prg")
    report = run(extended, replace(client, 'oServer:Run( { ;', 'oServer:Run( { "Extra" => 3, ;'))
    require(len(report["defaults"]) == 12 and not report["diagnostics"], report)
    print("OK new option discovered")
    server.write_text(replace(original, "ValType( xValue ) ==", "ValType( xValue ) !="))
    try:
        run(parse(work, folder, "core.prg"), client)
    except Unsupported as exc:
        require(str(exc) == "key or type validation changed", exc)
    else:
        raise AssertionError("invalid validation logic accepted")
    print("OK altered guard rejected")
    runtime(work, original)
