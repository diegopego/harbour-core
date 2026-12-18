"""An opt-in policy scoped to the physical source of comparison operators."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import subprocess

from hbp_profile import BIN, discover

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEMO = HERE / "comparisons"


def run(*args, folder=DEMO, success=True):
    proc = subprocess.run(args, cwd=folder, capture_output=True, timeout=60)
    assert (proc.returncode == 0) == success, (args, proc.stdout[-500:], proc.stderr[-500:])
    return proc.stdout + proc.stderr


with TemporaryDirectory() as tmp:
    work = Path(tmp)
    run("sh", HERE / "build-probe.sh", work, "--compare", folder=ROOT)
    compiler = work / "bindings"
    mk = BIN / "hbmk2"
    flags = ["-n", "-q0", "-i" + str(ROOT / "include")]
    out = work / "test.hrb"
    dest = ["-gh", "-o" + str(out)]
    run(BIN / "harbour", "mixed.prg", *flags, *dest)
    baseline = out.read_bytes()
    owned = ["--own=mixed.prg", "--own=./business.ch"]
    for mode in ([], ["-ke0"], ["-ke1"], ["-ke2", "-ke0"]):
        out.unlink(missing_ok=True)
        log = run(compiler, *owned, "mixed.prg", *flags, *mode, *dest)
        assert out.read_bytes() == baseline
        diagnostics = re.findall(rb"([^/]+)\((\d+)\) Warning W0038  Comparison '([^']+)' at byte (\d+)", log)
        if mode == ["-ke1"]:
            assert len(diagnostics) == 7, log
            assert [op for _, _, op, _ in diagnostics] == [b"=", b"!=", b"#", b"<>", b"==", b"==", b"=="]
            assert [file for file, *_ in diagnostics] == [b"mixed.prg"] * 6 + [b"business.ch"]
            for file, line, op, col in diagnostics:
                raw = (DEMO / file.decode()).read_bytes().splitlines()[int(line) - 1]
                start = int(col) - 1
                assert raw[start:start + len(op)] == op
        else:
            assert b"W0038" not in log
    # A comparison passed to a third-party command remains application code.
    log = run(compiler, owned[0], "mixed.prg", *flags, "-ke1", *dest)
    assert log.count(b"W0038") == 6 and b"mixed.prg(8)" in log
    for file, selected in (("mixed.prg", "mixed.prg"), ("mixed.prg", "business.ch"),
                           ("main.prg", "vendor/api.ch"), ("compare.prg", "compare.prg")):
        out.unlink(missing_ok=True)
        log = run(compiler, "--own=" + selected, file, *flags, "-ke2", *dest, success=False)
        assert b"E0083" in log and selected.encode() in log and not out.exists(), log
    run(compiler, "--own=missing.prg", "main.prg", *flags, "-ke1", *dest, success=False)
    print("OK warning/error levels, locations, header selection and bytecode")

    # Build a library independently. Its own == is legal even in the strict consumer.
    run(mk, "vendor/api.prg", "-hblib", "-quiet", "-q0", "-o" + str(work / "thirdparty"))
    lib = work / "libthirdparty.a"
    saved = lib.read_bytes()
    main = work / "main.c"
    run(compiler, "--own=main.prg", "main.prg", *flags, "-ke2", "-o" + str(main))
    app = work / "app"
    run(mk, main, "compare.prg", "-L" + str(work), "-lthirdparty", "-quiet", "-q0",
        "-gtstd", "-o" + str(app))
    rows = [json.loads(row) for row in run(app).splitlines()]
    assert rows == [[False, True, True, False, True, False, True, True, True]] * 2
    assert lib.read_bytes() == saved
    print("OK independent library, imported CH, explicit comparisons, SET EXACT OFF/ON")

    for project in ("tests/ast/ppmatch/projeto/loja.hbp", "contrib/hbtip/hbtip.hbp",
                    "contrib/hbhttpd/hbhttpd.hbp", "extras/hbxlsxml/hbxlsxml.hbp",
                    "extras/httpsrv/uhttpd.hbp", "contrib/xhb/xhb.hbp"):
        path = ROOT / project
        profile = discover(path)
        count = 0
        for module in profile.modules:
            args = [module, *profile.options, *("-i" + str(d) for d in profile.includes),
                    "-es0", "-q0", *dest]
            out.unlink(missing_ok=True)
            run(BIN / "harbour", *args, folder=path.parent)
            original = out.read_bytes()
            out.unlink()
            log = run(compiler, "--own=" + module, "-ke1", *args, folder=path.parent)
            assert out.read_bytes() == original
            count += log.count(b"W0038")
        print(path.name, len(profile.modules), "identical HRBs,", count, "warnings")
