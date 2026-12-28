"""Use the installed ABI 10 adapter in the historical 18-recipe runner."""
from pathlib import Path
import runpy
import sys

prefix, area = map(Path, sys.argv[1:])
sys.path.insert(0, str(prefix/'lib/hbci/current'))
import authority
assert authority.load()[1]
# The old test imports its own build and transport before loading the new decoder.
sys.path.pop(0)
del sys.modules['build']
sys.argv = ['cumulative.py', str(area)]
source = Path(__file__).resolve().parent.parent/'hbci/tests/cumulative.py'
runpy.run_path(str(source), run_name='__main__')
