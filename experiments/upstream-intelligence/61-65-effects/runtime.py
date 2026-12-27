from pathlib import Path
import subprocess
import json
import sys
from isolated import observe

lab = Path(__file__).resolve().parent
area = Path(sys.argv[1])
hbmk = lab.parents[2] / "bin/linux/gcc/hbmk2"
sessions = {}
for name, expected in (("shared", "9 1 1 8 7"), ("scopes", "6 3 1 2 1 1 2 11 12 11 1 2 1"),
                       ("blocks", "1 2 1 3")):
    product = area / name
    subprocess.run([hbmk, lab / "fixtures" / (name + ".prg"), "-main=" + name.upper(), "-gtcgi", "-mt",
                    "-quiet", "-q0", "-o" + str(product)], cwd=area, check=True, stdout=sys.stderr)
    sessions[name] = observe(product, expected)
print(json.dumps(sessions, indent=2))
