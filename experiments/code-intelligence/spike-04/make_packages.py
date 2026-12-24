"""Create independent task directories with a local Harbour toolchain."""
import argparse
import json
from pathlib import Path
import random
import shutil

HERE = Path(__file__).resolve().parent
SEED = 4137
ECONOMIC = {1, 3}
AST = ("hbp_profile", "routine_preview", "bindings", "project_symbols",
       "syntax_tree", "routines", "hrb_check")


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def generate(work, output):
    output.mkdir()
    tasks = json.loads((HERE / "tasks.json").read_text())
    order = list(range(1, 7))
    random.Random(SEED).shuffle(order)
    arm_a = {pair: index % 2 for index, pair in enumerate(order)}
    for arm, flips in (("A", 0), ("B", 1)):
        pkg = output / arm
        runtime = pkg / "runtime"
        tree = runtime / "tree"
        for name in ("harbour", "hbmk2"):
            rel = Path("bin/linux/gcc") / name
            copy(work / "tree" / rel, tree / rel)
        for dirname in ("include", "lib/linux/gcc"):
            shutil.copytree(work / "tree" / dirname, tree / dirname)
        tools = (HERE / "TOOLS-A.md").read_text()
        if arm == "B":
            for name in AST:
                rel = Path(f"tests/ast/{name}.py")
                copy(work / "tree" / rel, tree / rel)
            for name in ("tools/bindings", "tools/indexer", "syntax/bindings"):
                copy(work / name, runtime / name)
            copy(HERE.parent / "spike-03/query.py", pkg / "tools/query.py")
            copy(HERE / "consult.py", pkg / "tools/consult.py")
            tools += (HERE / "TOOLS-B.md").read_text()
        (pkg / "TOOLS.md").write_text(tools)
        copy(HERE / f"PROMPT-{arm}.txt", pkg / "PROMPT.txt")
        sections = {True: ["# Econômico"], False: ["# Adicionais para o modo completo"]}
        for key, task in tasks.items():
            pair = task["pair"]
            if task["side"] != arm_a[pair] ^ flips:
                continue
            shutil.copytree(HERE / "fixtures" / key, pkg / "tasks" / key)
            sections[pair in ECONOMIC].append(f"## {key}\n\n{task['task']}\n\n{task['fields']}")
        (pkg / "TASKS.md").write_text("\n\n".join(sections[True] + sections[False]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    generate(args.work.resolve(), args.output.resolve())
