from pathlib import Path
import sys
base = Path('experiments/upstream-intelligence/s1-integrity/gate.py').resolve()
d = Path(sys.argv[1])/'owners'
d.mkdir()
sys.argv[1] = str(d)
env = dict(__file__=str(base))
exec(compile(base.read_text(),str(base),'exec'),env)
body = env['single'] + 'STATIC FUNCTION Tail()\n   RETURN 40\n'
before = env['prepare'](body)
env['check']('tail-stable',before,'excepted')
env['prepare'](body.replace('40','41'))
env['check']('tail-only',before,'review')
