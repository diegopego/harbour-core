"""Build the official compiler sources and the temporary observer variant."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

LAB = Path(__file__).resolve().parent
OFFICIAL = "4b1fbdf964b8520ccd3a03d710512e50df682f53"
ENV = {"LC_ALL": "C", "TZ": "UTC"}
FLAGS = ["-O2", "-std=gnu99"]
OBSERVER_ABI = 16


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(args, cwd, **kwargs):
    env = dict(ENV, PATH=os.defpath, GIT_OPTIONAL_LOCKS="0", SOURCE_DATE_EPOCH="1798067640")
    env["TMPDIR"] = str(cwd)
    return subprocess.check_output(args, cwd=cwd, env=env, **kwargs)


def sources(root, group):
    folder = root / "src" / group
    makefile = (folder / "Makefile").read_text()
    names = re.search(r"^C_SOURCES := \\\n((?:^ +[^\n]*\n)+)", makefile, re.M)[1]
    return [folder / name for name in re.findall(r"[\w]+\.c", names)]


def parser_tables(source):
    # Generated arrays only, with no reconstruction of parser behavior.
    text = source.read_text()
    names = ("yytranslate", "yypact", "yydefact", "yypgoto", "yydefgoto",
             "yytable", "yycheck", "yystos", "yyr1", "yyr2")
    return {name: list(map(int, re.findall(r"-?\d+", re.search(
        rf"\b{name}\[\]\s*=\s*\{{([^}}]*)\}}", text)[1]))) for name in names}


def token_codes(header):
    return dict(re.findall(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(-?\d+)", header.read_text(), re.M))


def constants(area, includes):
    # Only discover C names. GCC supplies every value, including aliases
    # and expressions. Refuse incomplete, non-contiguous opcode domains.
    names = ["HB_ET_STRING", "HB_ET_FUNCALL", "HB_ET_SEND", "HB_ET_VARREF", "HB_ET_VARIABLE"]
    for header, pattern in [('hbpcode.h', r'^\s*(HB_P_\w+)\b'),
                            ('hbcomp.h', r'^#define\s+(HB_VS(?:COMP)?_\w+)\b')]:
        names.extend(re.findall(pattern, (includes / header).read_text(), re.M))
    source = area / 'constants.c'
    source.write_text('#include "hbcomp.h"\n#include "hbpcode.h"\nint main(void){\n' +
                      ''.join(f'printf("{n} %d\\n", (int){n});\n' for n in names) + 'return 0;}\n')
    run(['gcc', *FLAGS, f'-I{includes}', source, '-o', area/'constants'], area)
    values = {n:int(v) for n,v in (line.split() for line in run([area/'constants'], area).decode().splitlines())}
    codes = [n for n in names if n.startswith('HB_P_') and n != 'HB_P_LAST_PCODE']
    if not codes or sorted(values[n] for n in codes) != list(range(values['HB_P_LAST_PCODE'])):
        raise ValueError('enum de instruções incompatível')
    return values


def build(area, root, *, profile=False, suppress_declared_type=False):
    start = time.perf_counter()
    area.mkdir()
    for target in ["src", "include", "config", "utils/hbmk2", "Makefile", "ChangeLog.txt"]:
        run(["git", "diff", "--exit-code", OFFICIAL, "--", target], root)
    definitions = constants(area, root/'include')
    patch = LAB / "compiler.patch"
    modified = [Path(line[6:]) for line in patch.read_text().splitlines() if line.startswith("--- a/")]
    overlay = area / "overlay"
    for name in modified:
        target = overlay / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)
    run(["patch", "--batch", "--fuzz=0", "-p1", "-i", patch], overlay)
    flags = [*FLAGS, *(["-pg"] if profile else []), f"-I{area}", f"-I{root / 'include'}"]

    def cc(source, output, extra=()):
        run(["gcc", *extra, *flags, "-c", source, "-o", output], area)
        return output

    def link(output, objects):
        run(["gcc", *(["-pg"] if profile else []), *objects, "-lm", "-lrt", "-o", output], area)

    common = [cc(path, area / f"common-{path.stem}.o", ["-fPIC", "-ffunction-sections", "-fdata-sections"])
              for path in [*sources(root, "common"), *sources(root, "nortl")]]
    pp = cc(root / "src/pp/ppcore.c", area / "ppcore.o", ["-fPIC", "-ffunction-sections", "-fdata-sections"])
    adapter = cc(LAB/'authority.c', area/'authority.o', ['-fPIC'])
    library = area/'authority.so'
    (area/'exports').write_text('{ global: hbci_keyword; local: *; };')
    run(['gcc', '-shared', '-Wl,--gc-sections,-z,defs,--version-script=exports', adapter, pp, *common,
         '-lm', '-lrt', '-o', library], area)
    link(area / "hbpp", [cc(root / "src/pp/hbpp.c", area / "hbpp.o"),
                        *(obj for obj in common if obj.name != "common-hbverdsp.o")])
    run([area / "hbpp", root / "include/hbstdgen.ch", "-opptable.c", "-q2",
         f"-c{root / 'ChangeLog.txt'}", "-vhbverbld.h"], area)
    table = cc(area / "pptable.c", area / "pptable.o")
    selected = [*(path for path in sources(root, "compiler") if path.name != "hbcmplib.c"),
                root / "src/main/harbour.c"]
    shared = [cc(path, area / f"plain-{path.stem}.o")
              for path in selected if path.relative_to(root) not in modified]

    binaries = {}
    for observer in (False, True):
        name = "observed" if observer else "reference"
        folder = area / name
        folder.mkdir()
        tree = overlay if observer else root
        grammar = tree / "src/compiler/harbour.y"
        run(["bison", "-d", "-o", "harboury.c", grammar], folder)
        extra = [f"-I{folder}"]
        if observer:
            extra += [f"-I{LAB}", f"-I{overlay / 'include'}"]
            if suppress_declared_type:
                extra += ["-DHB_HBCI_SUPPRESS_DECLARED_TYPE"]
        chosen = [tree / path.relative_to(root) for path in selected if path.relative_to(root) in modified]
        chosen.append(folder / "harboury.c")
        if observer:
            chosen += [overlay / "src/pp/ppcore.c", LAB / "observer.c"]
        objects = [cc(path, folder / f"{path.stem}.o", extra) for path in chosen]
        binary = folder / "harbour"
        support = common
        if observer:
            # Keep the unmodified common object for the reference, PP and authority library.
            support = [obj for obj in common if obj.name != "common-expropt2.o"]
            objects.append(cc(overlay / "src/common/expropt2.c", folder / "expropt2.o", extra))
        link(binary, [*objects, *shared, table, *([] if observer else [pp]), *support])
        binaries[name] = {"path": str(binary), "sha256": sha(binary.read_bytes()),
                          "version": OFFICIAL}

    trees = [area / variant / "harboury.c" for variant in binaries]
    tables, observed_tables = [parser_tables(path) for path in trees]
    if observed_tables != tables:
        raise ValueError("tabelas Bison divergentes")
    tokens, observed_tokens = [token_codes(path.with_suffix(".h")) for path in trees]
    if tokens != observed_tokens:
        raise ValueError("códigos de tokens Bison divergentes")

    paths = ("src", "include", "config", "utils/hbmk2", "Makefile", "ChangeLog.txt")
    objects = run(["git", "rev-parse", *(f"{OFFICIAL}:{path}" for path in paths)], root)
    manifest = dict(base=OFFICIAL, constants=definitions, observer_abi=OBSERVER_ABI,
                    constants_sha256=sha(json.dumps(definitions, sort_keys=True).encode()),
                    authority_sha256=sha(library.read_bytes()),
                    source_objects=dict(zip(paths, objects.decode().splitlines(), strict=True)), parser_tables={name: len(data) for name, data in tables.items()},
                    parser_token_codes=len(tokens), token_codes=tokens, binaries=binaries, flags=FLAGS,
                    standard_sha256=sha((area / "pptable.c").read_bytes()),
                    instrument_sha256=sha(b"".join(path.read_bytes() for path in
                                                  (patch, LAB / "observer.c", LAB / "observer.h", LAB / "authority.c"))),
                    tools={name: sha(Path(shutil.which(name, path=os.defpath)).read_bytes())
                           for name in ("gcc", "ld", "bison", "patch", "git", "python3")},
                    declared_type_suppressed=suppress_declared_type,
                    build_ms=(time.perf_counter() - start) * 1000)
    (area / "build.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def coordinator(stage, root):
    """Optional private hbmk2. Keep ordinary installation usable without Core binaries."""
    tool = root / "bin/linux/gcc/hbmk2"
    if not tool.is_file():
        return
    import tempfile
    with tempfile.TemporaryDirectory(dir=stage) as tmp:
        folder = Path(tmp)
        for name in ("hbmk2.prg", "pkg_dynl.hbm", "pkg_inst.hbm"):
            shutil.copyfile(root / "utils/hbmk2" / name, folder / name)
        run(["patch", "--batch", "--fuzz=0", "-p0", "-i", LAB / "hbmk-event.patch"], folder)
        run([tool, "hbmk2.prg", "-run-", "-autohbm-", "-mt", "-q0", "-w3", "-es2",
             "-kmo", "-l", "-u", "-main=__hbmk_public_entry", "-DHBMK_USE_CUSTMAIN",
             "-DHB_HAS_GPM", "-DHBMK_WITH_BUILTIN_HEADERS_ALL", "-o" + str(stage / "hbmk2")], folder)
