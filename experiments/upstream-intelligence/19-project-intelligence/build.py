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
ROOT = LAB.parents[2]
PRIOR = ROOT / "experiments/upstream-intelligence/17-live-unit"
OFFICIAL = "4b1fbdf964b8520ccd3a03d710512e50df682f53"
ENV = {"LC_ALL": "C", "TZ": "UTC"}
FLAGS = ["-O2", "-std=gnu99"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(args, cwd, **kwargs):
    env = dict(ENV, PATH=os.defpath, GIT_OPTIONAL_LOCKS="0", SOURCE_DATE_EPOCH="1798067640")
    if cwd != ROOT:
        env["TMPDIR"] = str(cwd)
    return subprocess.check_output(args, cwd=cwd, env=env, **kwargs)


def sources(group):
    folder = ROOT / "src" / group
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


def build(area):
    start = time.perf_counter()
    area.mkdir()
    for target in ["src", "include", "config", "utils/hbmk2", "Makefile", "ChangeLog.txt"]:
        run(["git", "diff", "--exit-code", OFFICIAL, "--", target], ROOT)
    patch = LAB / "compiler.patch"
    modified = [Path(line[6:]) for line in patch.read_text().splitlines() if line.startswith("--- a/")]
    overlay = area / "overlay"
    for name in modified:
        target = overlay / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    run(["patch", "--batch", "--fuzz=0", "-p1", "-i", patch], overlay)
    flags = [*FLAGS, f"-I{area}", f"-I{ROOT / 'include'}"]

    def cc(source, output, extra=()):
        run(["gcc", *extra, *flags, "-c", source, "-o", output], area)
        return output

    def link(output, objects):
        run(["gcc", *objects, "-lm", "-lrt", "-o", output], area)

    common = [cc(path, area / f"common-{path.stem}.o")
              for path in [*sources("common"), *sources("nortl")]]
    pp = cc(ROOT / "src/pp/ppcore.c", area / "ppcore.o")
    link(area / "hbpp", [cc(ROOT / "src/pp/hbpp.c", area / "hbpp.o"),
                        *(obj for obj in common if obj.name != "common-hbverdsp.o")])
    run([area / "hbpp", ROOT / "include/hbstdgen.ch", "-opptable.c", "-q2",
         f"-c{ROOT / 'ChangeLog.txt'}", "-vhbverbld.h"], area)
    table = cc(area / "pptable.c", area / "pptable.o")
    selected = [*(path for path in sources("compiler") if path.name != "hbcmplib.c"),
                ROOT / "src/main/harbour.c"]
    shared = [cc(path, area / f"plain-{path.stem}.o")
              for path in selected if path.relative_to(ROOT) not in modified]

    binaries = {}
    for observer in (False, True):
        name = "observed" if observer else "reference"
        folder = area / name
        folder.mkdir()
        tree = overlay if observer else ROOT
        grammar = tree / "src/compiler/harbour.y"
        run(["bison", "-d", "-o", "harboury.c", grammar], folder)
        extra = [f"-I{folder}"]
        if observer:
            extra += [f"-I{LAB}", f"-I{overlay / 'include'}"]
        chosen = [tree / path.relative_to(ROOT) for path in selected if path.relative_to(ROOT) in modified]
        chosen.append(folder / "harboury.c")
        if observer:
            chosen += [overlay / "src/pp/ppcore.c", LAB / "observer.c"]
        objects = [cc(path, folder / f"{path.stem}.o", extra) for path in chosen]
        binary = folder / "harbour"
        link(binary, [*objects, *shared, table, *([] if observer else [pp]), *common])
        binaries[name] = {"path": str(binary), "sha256": sha(binary.read_bytes()),
                          "version": run([binary, "-build"], area, stderr=subprocess.DEVNULL).decode().splitlines()[0]}

    trees = [area / variant / "harboury.c" for variant in binaries]
    tables, observed_tables = [parser_tables(path) for path in trees]
    assert observed_tables == tables, "tabelas Bison divergentes"
    tokens, observed_tokens = [token_codes(path.with_suffix(".h")) for path in trees]
    assert tokens == observed_tokens, "códigos de tokens Bison divergentes"

    paths = ("src", "include", "config", "utils/hbmk2", "Makefile", "ChangeLog.txt")
    objects = run(["git", "rev-parse", *(f"{OFFICIAL}:{path}" for path in paths)], ROOT)
    manifest = dict(base=OFFICIAL, source_objects=dict(zip(paths, objects.decode().splitlines(), strict=True)), parser_tables={name: len(data) for name, data in tables.items()},
                    parser_token_codes=len(tokens), binaries=binaries, flags=FLAGS,
                    standard_sha256=sha((area / "pptable.c").read_bytes()),
                    instrument_sha256=sha(b"".join(path.read_bytes() for path in
                                                  (patch, LAB / "observer.c", LAB / "observer.h"))),
                    tools={name: run([name, "--version"], area).decode().splitlines()[0]
                           for name in ("gcc", "ld", "bison", "patch", "git", "python3")},
                    build_ms=(time.perf_counter() - start) * 1000)
    (area / "build.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    import sys
    print(json.dumps(build(Path(sys.argv[1]).resolve()), indent=2))
