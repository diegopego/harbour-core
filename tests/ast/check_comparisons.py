"""An opt-in policy scoped to the physical source of comparison operators."""
from itertools import product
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
        diagnostics = re.findall(rb"([^/]+)\((\d+)\) Warning W003[89]  (?:Comparison|Exact comparison) '([^']+)' at byte (\d+)", log)
        if mode == ["-ke1"]:
            assert len(diagnostics) == 7, log
            assert [op for _, _, op, _ in diagnostics] == [b"=", b"!=", b"#", b"<>", b"==", b"==", b"=="]
            assert [file for file, *_ in diagnostics] == [b"mixed.prg"] * 6 + [b"business.ch"]
            for file, line, op, col in diagnostics:
                raw = (DEMO / file.decode()).read_bytes().splitlines()[int(line) - 1]
                start = int(col) - 1
                assert raw[start:start + len(op)] == op
        else:
            assert not re.search(rb"W00(?:38|39|40)", log)
    # A comparison passed to a third-party command remains application code.
    log = run(compiler, owned[0], "mixed.prg", *flags, "-ke1", *dest)
    assert log.count(b"W0038") == 4 and log.count(b"W0039") == 2 and b"mixed.prg(8)" in log
    for file, selected in (("mixed.prg", "mixed.prg"), ("mixed.prg", "business.ch"),
                           ("main.prg", "vendor/api.ch"), ("compare.prg", "compare.prg")):
        out.unlink(missing_ok=True)
        log = run(compiler, "--own=" + selected, file, *flags, "-ke2", *dest, success=False)
        code = b"E0083" if selected == "mixed.prg" else b"E0084"
        assert code in log and selected.encode() in log and not out.exists(), log
    run(compiler, "--own=missing.prg", "main.prg", *flags, "-ke1", *dest, success=False)
    print("OK warning/error levels, locations, header selection and bytecode")

    # The same source line contains both a comparison and an assignment.
    src = "operators.prg"
    selected = ["--own=" + src, "--own=business.ch"]
    run(BIN / "harbour", src, *flags, *dest)
    original = out.read_bytes()
    rules = [("a", b"W0040", b"E0085", 3),
             ("l", b"W0038", b"E0083", 2),
             ("q", b"W0039", b"E0084", 1)]
    for levels in product(range(3), repeat=3):
        options = ["-k" + rule[0] + str(level) for rule, level in zip(rules, levels)]
        out.unlink(missing_ok=True)
        log = run(compiler, *selected, src, *flags, *options, *dest, success=2 not in levels)
        assert out.exists() == (2 not in levels), (levels, log)
        if out.exists():
            assert out.read_bytes() == original
        for (_, warning, error, expected), level in zip(rules, levels):
            # The compiler suppresses further errors on a failed statement.
            if level != 2:
                assert error not in log, (levels, log)
            if level != 1:
                assert warning not in log, (levels, log)
            elif 2 not in levels:
                assert log.count(warning) == expected, (levels, log)
        if 2 in levels:
            assert any(code in log for _, _, code, _ in rules), (levels, log)
    log = run(compiler, *selected, src, *flags, "-ka1l1q1", *dest)
    assert b"operators.prg(6) Warning W0040  Assignment '=' at byte 11" in log
    assert b"operators.prg(6) Warning W0038  Comparison '=' at byte 15" in log
    assert b"operators.prg(7) Warning W0040" in log and b"business.ch(2) Warning W0040" in log
    assert b"vendor/api.ch" not in log
    log = run(compiler, *selected, src, *flags, "-ke1", "-kq0", *dest)
    assert log.count(b"W0038") == 2 and b"W0039" not in log and b"W0040" not in log
    for letter, *_ in rules:
        run(compiler, *selected, src, *flags, "-k" + letter + "3", *dest, success=False)
    print("OK 27 policy combinations, FOR, mixed line and CH provenance")

    # Build a library independently. Its own == is legal even in the strict consumer.
    run(mk, "vendor/api.prg", "-hblib", "-quiet", "-q0", "-o" + str(work / "thirdparty"))
    lib = work / "libthirdparty.a"
    saved = lib.read_bytes()
    main = work / "main.c"
    run(compiler, "--own=main.prg", "main.prg", *flags, "-ka2l2q2", "-o" + str(main))
    app = work / "app"
    primitives = work / "compare.c"
    run(compiler, "--own=compare.prg", "compare.prg", *flags, "-ka2l2q0", "-o" + str(primitives))
    run(mk, main, primitives, "-L" + str(work), "-lthirdparty", "-quiet", "-q0",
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
        counts = [0, 0, 0]
        for module in profile.modules:
            args = [module, *profile.options, *("-i" + str(d) for d in profile.includes),
                    "-es0", "-q0", *dest]
            out.unlink(missing_ok=True)
            run(BIN / "harbour", *args, folder=path.parent)
            original = out.read_bytes()
            out.unlink()
            log = run(compiler, "--own=" + module, "-ka1l1q1", *args, folder=path.parent)
            assert out.read_bytes() == original
            for i, (_, code, _, _) in enumerate(rules):
                counts[i] += log.count(code)
        print(path.name, len(profile.modules), "identical HRBs,", counts, "assignment/loose/exact warnings")

    # Use the actual policy-enabled compiler, including for hbtest's own sources.
    suite = ROOT / "utils/hbtest"
    sources = []
    for module in (suite / "hbtest.hbp").read_text().splitlines():
        if module.endswith(".prg"):
            target = work / Path(module).with_suffix(".c")
            run(compiler, "--own=" + module, module, *flags, "-w3", "-es0", "-kmo",
                "-ka1l1q1", "-o" + str(target), folder=suite)
            sources.append(target)
    program = work / "tests"
    run(mk, *sources, suite / "rt_miscc.c", "-quiet", "-q0", "-gtstd", "-o" + str(program), folder=work)
    result = run(program, folder=work)
    assert re.search(rb"Test calls failed:\s+0\b", result), result[-500:]
    print(result[-230:].decode(errors="replace"))
