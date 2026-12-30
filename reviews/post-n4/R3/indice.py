"""R3. Só opera em projeto e estado descartáveis criados aqui."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def probe(cli, area):
    project = area / "project"
    project.mkdir()
    state = area / "state"
    source = project / "a.prg"
    source.write_text("""FUNCTION R3( p AS NUMERIC )
   LOCAL x AS CHARACTER
   x := Eco( p )
   RETURN x
STATIC FUNCTION Eco( y AS NUMERIC )
   RETURN y
""")

    def run(*args):
        cmd = [cli, "--project", project, "--state-dir", state, "--profile", "w3", *args]
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(args, result.returncode, result.stdout, result.stderr)
        if args[0] != "rename-preview":
            result.check_returncode()
            return json.loads(result.stdout)

    def at(line, column):
        return run("declared-type", "--at", "a.prg", line, column)["rows"][0]["id"]

    abi = run("version")["observer_abi"]
    run("init", "--file", "a.prg", "--warnings", "3")
    run("index")
    old = at("2", "10")
    param = at("1", "14")
    preview = ("rename-preview", "--at", "a.prg", "2", "10", "--to", "nova")
    if abi == 15:
        run("call-relations", "--at", "a.prg", "3", "9")
        run(*preview)
    source.write_text(source.read_text().replace("CHARACTER", "LOGICAL"))
    run("declared-type", "--id", old)
    run("update")
    run("declared-type", "--id", old)
    current = at("2", "10")
    _, generation, local = current.split(":")
    parameter = at("1", "14").split(":")[2]
    assert parameter == param.split(":")[2] and old != current
    index, = state.glob("*/index.sqlite")
    db = sqlite3.connect(index)
    with db:
        raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (generation,)).fetchone()
        data = json.loads(raw)
        facts = data["declared_types"]
        facts[local] = facts[parameter]
        db.execute("UPDATE generation SET provenance=? WHERE id=?", (json.dumps(data), generation))
    db.close()
    run("declared-type", "--id", current, "--details")
    if abi == 15:
        run(*preview)


with tempfile.TemporaryDirectory(dir="/tmp", prefix="r3-index-") as tmp:
    probe(Path(sys.argv[1]).absolute(), Path(tmp))
