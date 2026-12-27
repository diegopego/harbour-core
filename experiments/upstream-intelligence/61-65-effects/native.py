"""Extend the private 8B overlay only in the disposable build directory."""
from pathlib import Path
import shutil
import sys

lab = Path(__file__).resolve().parent
old = lab.parent / "60a-60e-architecture"
sys.path.insert(0, str(old))
import build_native

area = Path(sys.argv[1]).resolve()
overlay = area / "sources"
overlay.mkdir(parents=True)
for name in ("native.c", "native.h", "native.patch"):
    shutil.copyfile(old / name, overlay / name)
with (overlay / "native.patch").open("a") as patch:
    patch.write("""--- a/src/compiler/hbmain.c
+++ b/src/compiler/hbmain.c
@@ -2887,1 +2887,3 @@
+            if( HB_COMP_PARAM->hbci8b )
+               reference_event( HB_COMP_PARAM->functions.pLast->szName, iVar, szVarName );
             hb_compGenPCode3( HB_P_PUSHLOCALREF, HB_LOBYTE( iVar ), HB_HIBYTE( iVar ), HB_COMP_PARAM );
""")
with (overlay / "native.h").open("a") as header:
    header.write("void reference_event( const char *, int, const char * );\n")
# Independent of B's stack interpreter, including after its first gap.
implementation = overlay / "native.c"
text = implementation.read_text()
point = "      if( active )"
assert text.count(point) == 1
implementation.write_text(text.replace(point, """      if( code[ 0 ] == HB_P_POPSTATIC )
         emit( context, 'Z', offset, HB_PCODE_MKUSHORT( code + 1 ), line, NULL );
""" + point))
with implementation.open("a") as source:
    source.write((lab / "reference.c").read_text())
build_native.LAB = overlay
build_native.native(area / "bin", lab.parents[2])
