"""Build a control without either reduction tap. Keep the observer seal intact."""
from pathlib import Path
import subprocess
import sys

lab = Path(__file__).resolve().parent
sys.path.insert(0, str(lab.parent / "hbci/tests"))
from replay_install import materialize

area = Path(sys.argv[1])
package = area / "removed-package"
materialize(sys.argv[2], package)
patch = package / "hbci_runtime/compiler.patch"
text = patch.read_text()
assert text.count('hbci_step( pSelf, "reduce-') == 2
patch.write_text(text.replace('hbci_step( pSelf, "reduce-', 'if( 0 ) hbci_step( pSelf, "reduce-'))
subprocess.run([sys.executable, "-B", package / "install.py", "install", "--prefix", area / "removed",
                "--compiler-source", lab.parents[2]], check=True)
