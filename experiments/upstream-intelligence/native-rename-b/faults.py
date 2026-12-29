"""Build one disposable fault injector from the frozen package. Never distributed."""
from pathlib import Path
import subprocess
import sys

lab = Path(__file__).resolve().parent
core = lab.parents[2]
tool = lab.parent / "hbci"
sys.path.insert(0, str(tool / "tests"))
from replay_install import materialize

area = Path(sys.argv[1]).resolve()
package = area / "fault-package"
materialize(sys.argv[2], package)
runtime = package / "hbci_runtime"
source = runtime / "observer.c"
body = source.read_text()
anchor = '      record[ len++ ]'
assert body.count(anchor) == 1
hook = "   frame = owner_for( HB_COMP_PARAM->functions.pLast );"
start = body.index("void up17_resolved(")
i = body.index(hook, start)
body = body[:i] + """   if( preview && ! strcmp( getenv( "HBCI_PREVIEW" ), "disable-observer" ) )
      return;
""" + body[i:]
source.write_text(body.replace(anchor, r'''      /* Omit before fwrite, checksum and count. Keep decision counters intact. */
      if( getenv( "HBCI_PREVIEW" ) && ! strncmp( record, getenv( "HBCI_PREVIEW" ),
                                                strlen( getenv( "HBCI_PREVIEW" ) ) ) )
      {
         static int removed;
         if( ! removed++ )
            return;
      }
''' + anchor))
p = runtime / "preview.py"
p.write_text(p.read_text().replace('HBCI_PREVIEW="1"', 'HBCI_PREVIEW=os.environ["INJECT"]'))
subprocess.run([sys.executable, "-B", package / "install.py", "install", "--prefix", area / "fault",
                "--compiler-source", core], check=True)
