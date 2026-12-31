"""Transport cuts on genuine hbmk2 output. Temporary process only."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from unittest.mock import patch

d = Path(sys.argv[1])
sys.path.insert(0, str((d / "p/lib/hbci/current").resolve()))
import product
import workspace

root = d / "three"
area = workspace.identify(root, d / "three-state")
original = subprocess.run


def damaged(argv, *args, **kwargs):
    process = original(argv, *args, **kwargs)
    if Path(argv[0]).name == "hbmk2" and "-rebuild" in argv:
        assert process.returncode == 0
        if mode == "map":
            path, = [Path(a.split(",")[-1]) for a in argv if a.startswith("-ldflag=-Wl,-Map,")]
            path.write_text(path.read_text().replace("Linker script and memory map", "unsupported"))
        elif mode == "reference":
            process.stdout = process.stdout.replace(b": reference to ", b": ??? ")
            process.stderr = process.stderr.replace(b": reference to ", b": ??? ")
        elif mode == "definition":
            process.stdout = process.stdout.replace(b": definition of ", b": ??? ")
            process.stderr = process.stderr.replace(b": definition of ", b": ??? ")
        else:
            process.stdout = process.stdout.replace(b"Linker command:", b"Unknown phase:")
    return process


with workspace.lock(area, True), sqlite3.connect(area / "index.sqlite") as db:
    view, config = workspace.choose(workspace.read(area, root), "app.hbp")
    before = db.execute("SELECT id FROM build_evidence ORDER BY id").fetchall()
    for mode, reason in [("map", "mapa GNU"), ("reference", "trace GNU sem referência"),
                         ("definition", "trace GNU sem definição"), ("phase", "receita GCC divergente")]:
        with patch.object(subprocess, "run", damaged):
            try:
                product.collect(area, root, view, config, None)
            except ValueError as error:
                assert reason in str(error), error
            else:
                raise AssertionError(mode)
        assert before == db.execute("SELECT id FROM build_evidence ORDER BY id").fetchall()
        print(json.dumps(dict(case="transport", cut=mode, rejected=reason)))
