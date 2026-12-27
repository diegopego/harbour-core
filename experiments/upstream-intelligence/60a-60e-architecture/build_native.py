"""Compile the experimental overlay with the official frontend and build recipe."""
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "hbci/hbci_runtime"))
from build import FLAGS, build, run, sources


def native(area, root, baseline=None):
    area.mkdir()
    if baseline is None:
        baseline = area / "baseline"
        build(baseline, root)
    overlay = area / "overlay"
    for relative in ("src/compiler/hbmain.c", "include/hbcompdf.h"):
        path = overlay / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / relative, path)
    for header in ("hbcomp.h", "hbapi.h", "hbmacro.h"):
        shutil.copyfile(root / "include" / header, overlay / "include" / header)
    run(["patch", "--batch", "--fuzz=0", "-p1", "-i", LAB / "native.patch"], overlay)
    parser = baseline / "reference/harboury.c"
    selected = [parser, LAB / "native.c", root / "src/main/harbour.c"]
    selected.extend(overlay / "src/compiler/hbmain.c" if path.name == "hbmain.c" else path
                    for path in sources(root, "compiler") if path.name != "hbcmplib.c")
    objects = []
    for path in selected:
        output = area / (path.stem + ".o")
        run(["gcc", *FLAGS, f"-I{LAB}", f"-I{parser.parent}", f"-I{overlay / 'include'}",
             f"-I{baseline}", f"-I{root / 'include'}", "-c", path, "-o", output], area)
        objects.append(output)
    objects.extend([baseline / "pptable.o", baseline / "ppcore.o"])
    objects.extend(sorted(baseline.glob("common-*.o")))
    run(["gcc", *objects, "-lm", "-lrt", "-o", area / "harbour"], area)
    interface = area / "hbcmplib.o"
    run(["gcc", *FLAGS, f"-I{overlay / 'include'}", f"-I{root / 'include'}",
         "-c", root / "src/compiler/hbcmplib.c", "-o", interface], area)
    # Use the native hbmk2 build recipe and inject the experiment's compiler
    # objects before the runtime's archive group.
    toolset = root / "bin/linux/gcc"
    gpm = b"gpm_visiblepointer" in run(["nm", "-u", root / "lib/linux/gcc/libgttrm.a"], area)
    run([toolset / "hbmk2", root / "utils/hbmk2/hbmk2.prg",
         "-DHBMK_USE_CUSTMAIN", "-DHBMK_WITH_BUILTIN_HEADERS_ALL", "-u", "-mt",
         *(["-DHB_HAS_GPM"] if gpm else []),
         "-main=__hbmk_public_entry", f"-o{area / 'hbmk2'}", interface,
         *(obj for obj in objects if obj.parent == area and obj.stem != "harbour"),
         baseline / "pptable.o", baseline / "ppcore.o"], area)


if __name__ == "__main__":
    native(*(Path(arg).resolve() for arg in sys.argv[1:]))
