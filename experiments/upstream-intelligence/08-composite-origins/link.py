"""Build the 07 observers and replace only their preprocessor in C."""
import shutil


def build(previous, lab, directory):
    old = previous.old
    info = previous.build(old, previous.LAB, directory)
    observed = directory / "observed"
    source = directory / "ppcore.c"
    shutil.copyfile(observed / source.name, source)
    old.patch(source, lab / "join.patch", directory)
    flags = [*old.FLAGS, "-DUP03_OUTPUT", "-DUP03_PHYSICAL",
             f"-I{old.ROOT / 'include'}", f"-I{old.UP03}", f"-I{old.LAB}", f"-I{lab}"]
    obj = directory / "ppcore.o"
    old.run(["gcc", *flags, "-c", source.name, "-o", obj.name], directory)
    libraries = [f"-L{old.LIB}", *[f"-l{name}" for name in old.ARCHIVES], "-lm", "-lrt"]
    executable = directory / "composite"
    watched = info["links"]["C"]["providers"]
    link_map = directory / "composite.map"
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in watched)
    result = old.run(["gcc", old.MAIN, obj,
                      *[observed / f"{name}.o" for name in ("harboury", "complex", "hbmain")],
                      *libraries, f"-Wl,-Map,{link_map},{switches}", "-o", executable], directory)
    lines = result.stderr.decode().splitlines()
    for symbol, provider in watched.items():
        definitions = [line for line in lines if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0]
    excluded = info["links"]["C"]["excluded"]
    mapping = link_map.read_text()
    assert all(member not in mapping for member in excluded)
    assert "libhbcplr.a(ppcomp.o)" in mapping
    info["composite"] = {
        "providers": watched, "excluded": excluded,
        "flags": [*old.FLAGS, "-DUP03_OUTPUT", "-DUP03_PHYSICAL"],
        "libraries": [*old.ARCHIVES, "m", "rt"],
        "binary": old.channel(executable.read_bytes()),
        "inputs_sha256": {name: old.digest(lab / name) for name in ("join.patch", "join.inc")},
    }
    return info
