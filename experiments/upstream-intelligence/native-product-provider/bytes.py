"""Independent opaque section comparison for three controlled, disjoint archive pairs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

d = Path(sys.argv[1])
results = [json.loads(line) for line in (d / "results.jsonl").read_text().splitlines()]


def rodata(path):
    data = scratch / "section"
    subprocess.run(["objcopy", "--dump-section", ".rodata=" + str(data), path, scratch / "copy"], check=True)
    return data.read_bytes()


with tempfile.TemporaryDirectory(dir=d) as tmp:
    scratch = Path(tmp)
    for project, member, names in [("pair", "leaf.o", ["choice1", "choice2"]),
                                    ("seixo", "rio.o", ["sul", "norte"]),
                                    ("lagoa", "rio.o", ["norte", "sul"])]:
        patterns = {}
        for name in names:
            archive = d / project / ("lib" + name + ".a")
            obj = scratch / member
            obj.write_bytes(subprocess.check_output(["ar", "p", archive, member]))
            patterns[name] = rodata(obj)
        products = {}
        for elf in (d / (project + "-idx")).glob("*/product-*/program"):
            image = rodata(elf)
            hits = [name for name, block in patterns.items() if block in image]
            assert len(hits) == 1 and image.count(patterns[hits[0]]) == 1, hits
            products[hashlib.sha256(elf.read_bytes()).hexdigest()] = hits[0]
        assert len(products) == 2
        actual = list(dict.fromkeys(products[r["product"]] for r in results
                                    if r["case"] == project and "product" in r))
        assert actual == names, actual
        print(json.dumps(dict(case=project, rodata=actual, sizes=[len(x) for x in patterns.values()])))
