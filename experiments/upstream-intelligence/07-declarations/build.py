"""Compare the official parser and link temporary observers."""
import re
import shutil


def parser_tables(source):
    # Generated arrays only, with no reconstruction of parser behavior.
    text = source.read_text()
    names = ("yytranslate", "yypact", "yydefact", "yypgoto", "yydefgoto",
             "yytable", "yycheck", "yystos", "yyr1", "yyr2")
    return {name: list(map(int, re.findall(r"-?\d+", re.search(
        rf"\b{name}\[\]\s*=\s*\{{([^}}]*)\}}", text)[1]))) for name in names}


def token_codes(header):
    return dict(re.findall(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(-?\d+)", header.read_text(), re.M))


def build(old, lab, folder):
    root = old.ROOT
    source = root / "src/compiler"
    core = root / "src/pp/ppcore.c"
    inputs = [old.BIN, old.MAIN, root / "include/hbverbld.h", core]
    inputs += [source / name for name in (
        "harbour.y", "harbour.yyc", "harbour.yyh", "complex.c", "hbmain.c", "ppcomp.c")]
    for path in (root / "src/pp/obj/linux/gcc/pptable.c", root / "include/hbstdgen.ch",
                 root / "include/hbsetup.ch"):
        if path.is_file():
            inputs.append(path)
    inputs += [old.LIB / f"lib{name}.a" for name in old.ARCHIVES]
    for archive, stem, names in (
        ("hbpp", "src/pp", ("ppcore", "pptable")),
        ("hbcplr", "src/compiler", ("complex", "hbmain", "harboury", "ppcomp")),
    ):
        for name in names:
            member = root / stem / "obj/linux/gcc" / (name + ".o")
            archived = old.run(["ar", "p", old.LIB / f"lib{archive}.a", member.name], folder).stdout
            assert member.read_bytes() == archived, name
            inputs.append(member)

    flags = [*old.FLAGS, f"-I{root / 'include'}", f"-I{lab}", f"-I{old.LAB}", f"-I{old.UP03}"]
    libraries = [f"-L{old.LIB}", *[f"-l{name}" for name in old.ARCHIVES], "-lm", "-lrt"]

    def link(mode, directory, objects, expected, replaced=()):
        executable = folder / mode
        watched = ("hb_pp_tokenGet", "hb_compInitPP", "hb_comp_yyparse",
                   "hb_comp_yylex", "hb_compFunctionAdd")
        link_map = directory / "link.map"
        switches = ",".join(f"--trace-symbol={symbol}" for symbol in watched)
        log = old.run(["gcc", old.MAIN, *objects, *libraries, f"-Wl,-Map,{link_map},{switches}",
                       "-o", executable], directory).stderr.decode().splitlines()
        providers = {}
        for symbol, provider in zip(watched, expected, strict=True):
            matches = [line for line in log if line.endswith(f": definition of {symbol}")]
            assert len(matches) == 1 and (provider + ": definition") in matches[0], matches
            providers[symbol] = provider
        mapping = link_map.read_text()
        assert all(entry not in mapping for entry in replaced)
        assert "libhbcplr.a(ppcomp.o)" in mapping
        symbols = old.run(["nm", executable], directory).stdout
        assert re.search(rb"\bt hb_pp_CompilerSwitch$", symbols, re.M)
        return {"providers": providers, "excluded": list(replaced),
                "binary": old.channel(executable.read_bytes())}

    defaults = ["libhbpp.a(ppcore.o)", "libhbcplr.a(ppcomp.o)", "libhbcplr.a(harboury.o)",
                "libhbcplr.a(complex.o)", "libhbcplr.a(hbmain.o)"]
    reference = link("relinked", folder, [], defaults)
    assert (folder / "relinked").read_bytes() == old.BIN.read_bytes()

    official_tables = parser_tables(source / "harbour.yyc")
    official_tokens = token_codes(source / "harbour.yyh")
    assert len(official_tokens) > 100

    def parser(directory, instrumented):
        directory.mkdir()
        grammar = directory / "harbour.y"
        shutil.copyfile(source / "harbour.y", grammar)
        if instrumented:
            old.patch(grammar, lab / "parser.patch", directory)
        generated = old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], directory)
        c_file = directory / "harboury.c"
        header = directory / "harboury.h"
        tables = parser_tables(c_file)
        differences = [
            [name, i, original, rebuilt]
            for name, values in tables.items()
            for i, (original, rebuilt) in enumerate(zip(official_tables[name], values, strict=True))
            if original != rebuilt
        ]
        # The augmented start rule accepts; its LHS $accept has no goto.
        assert differences in ([], [["yydefgoto", 0, -1, 0]]), differences
        tokens = token_codes(header)
        assert all(tokens.get(name) == value for name, value in official_tokens.items())
        old.run(["gcc", *flags, "-c", "harboury.c", "-o", "harboury.o"], directory)
        return {"source": old.digest(c_file), "header": old.digest(header),
                "tables": {name: {"entries": len(values), "sha256": old.sha256(old.encode(values))}
                           for name, values in tables.items()},
                "shared_token_codes": len(official_tokens), "table_differences": differences,
                "bison_stderr": generated.stderr.decode()}

    plain = folder / "plain"
    parsers = {"plain": parser(plain, False)}
    links = {"relinked": reference, "D": link(
        "D", plain, [plain / "harboury.o"], [*defaults[:2], "/harboury.o", *defaults[3:]], defaults[2:3])}

    def pp(directory, instrumented):
        path = directory / "ppcore.c"
        shutil.copyfile(core, path)
        patches = [old.UP03 / f"{name}.patch" for name in ("copy", "output", "physical")]
        patches += [lab.parent / "04-pp-literals/literal.patch", old.UP05 / "predefined.patch",
                    old.LAB / "observe.patch"]
        if instrumented:
            patches.append(lab / "pp-sequence.patch")
        for delta in patches:
            old.patch(path, delta, directory)
        old.run(["gcc", *flags, "-DUP03_OUTPUT", "-DUP03_PHYSICAL", "-c", "ppcore.c",
                 "-o", "ppcore.o"], directory)
        return directory / "ppcore.o"

    baseline = folder / "baseline"
    baseline.mkdir()
    links["B"] = link("B", baseline, [pp(baseline, False)], ["/ppcore.o", *defaults[1:]], defaults[:1])
    observed = folder / "observed"
    parsers["observed"] = parser(observed, True)
    replacements = [pp(observed, True), observed / "harboury.o"]
    for name, delta in (("complex", "lexer"), ("hbmain", "registry")):
        local = observed / f"{name}.c"
        shutil.copyfile(source / local.name, local)
        old.patch(local, lab / f"{delta}.patch", observed)
        old.run(["gcc", *flags, "-c", local.name, "-o", f"{name}.o"], observed)
        replacements.append(observed / f"{name}.o")
    links["C"] = link("C", observed, replacements,
                      ["/ppcore.o", defaults[1], "/harboury.o", "/complex.o", "/hbmain.o"],
                      [defaults[i] for i in (0, 2, 3, 4)])
    return {"inputs_sha256": {path.relative_to(root).as_posix(): old.digest(path) for path in inputs},
            "links": links, "relinked_identical": True, "parser": parsers,
            "flags": old.FLAGS,
            "tools": {name: old.run([name, option], folder).stdout.decode().splitlines()[0]
                      for name, option in (("bison", "--version"), ("gcc", "-dumpfullversion"),
                                           ("ld", "--version"), ("python3", "--version"))},
            "version": old.run([old.BIN, "-build"], folder).stdout.decode().splitlines()[0]}
