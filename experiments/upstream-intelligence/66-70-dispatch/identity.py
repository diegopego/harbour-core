"""Compare installed PP facts and the ordinary compiler with the 08 oracle."""
from pathlib import Path
import json
import subprocess
import sys

lab = Path(__file__).resolve().parent
root = lab.parents[2]
area, cli = map(Path, sys.argv[1:])
source = "src/rtl/tgetlist.prg"
out = {}
for profile, declaration, body in (("original", 78, 146), ("sem-c53", 80, 148)):
    def ask(*args):
        return json.loads(subprocess.check_output([cli, "--project", root, "--profile", profile,
                                                  "--state-dir", area / "state", *args]))

    alt = declaration == 80
    ask("init", "--file", source, "-I", "include", "--mode", "0", *(["--without-c53"] if alt else []))
    index = ask("index")
    result = ask("classes", "--name", "ReadModal", "--details")
    assert result["summary"]["accepted"] == 1, result["diagnostics"]
    row, = result["rows"]
    assert row["compiled_name"] == "HBGETLIST_READMODAL"
    assert row["declaration_site"]["line"] == declaration and row["implementation_line"] == body
    parts = [(bytes.fromhex(p["bytes"]).decode(), p["line"], p["interval"]) for p in row["spelling_fragments"]]
    assert parts == [("HBGetList", 71, [2652, 2661]), ("_", 128, [5563, 5564]),
                     ("ReadModal", declaration, [2836, 2845] if alt else [2754, 2763])]
    subprocess.run([root / "bin/linux/gcc/harbour", source, "-q0", "-n", "-m", "-gc0", "-iinclude",
                    "-o" + str(area) + "/", *(["-undef:HB_COMPAT_C53"] if alt else [])],
                   cwd=root, check=True, stdout=sys.stderr)
    assert "HB_FUNC_STATIC( HBGETLIST_READMODAL )" in (area / "tgetlist.c").read_text()
    out[profile] = dict(snapshot=index["snapshot"], parts=parts, body=body, compiled=row["compiled_name"],
                        steps=[(s["node"], s["rule"]["name"], s["rule"]["origin"], s["expansion"]["origin"])
                               for s in row["implementation_steps"]])
print(json.dumps(out, ensure_ascii=False))
