"""Validate generated packages using private copies and native Harbour controls."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from evaluate import expected_ids, load
from make_packages import AST, HERE


def run(command, folder):
    return subprocess.run(command, cwd=folder, check=True, capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, timeout=30).stdout


def normalized(text):
    return re.sub(r"\s*\|\s*", "|", " ".join(text.split()))


def manifest(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob("*") if p.is_file()}


def native(package, task, key, gold):
    compiler = package / "runtime/tree/bin/linux/gcc"
    with TemporaryDirectory(prefix="spike04-native-") as temp:
        root = Path(temp) / "sources"
        shutil.copytree(package / "tasks" / key, root)
        entry = (root / "projeto.hbp").read_text().splitlines()[1]
        raw = (root / entry).read_text()
        symbol = re.search(r"^FUNCTION (\w+)\(", next(
            p.read_text() for p in root.glob("*.prg") if p.name != entry), re.M)[1]
        if task["pair"] == 2 and key == "lima":
            symbol = "Giro"

        def build(*flags):
            binary = root / "app"
            binary.unlink(missing_ok=True)
            run([compiler / "hbmk2", "projeto.hbp", "-q0", "-quiet", "-oapp", *flags], root)
            return normalized(run([binary], root))

        outputs = [build()]
        if task["pair"] == 3:
            outputs.append(build("-dOWN_WORKER"))
        assert outputs == [normalized(item) for item in gold["runtime"]], (key, outputs)
        checks = {"runtime": outputs}
        if task["pair"] == 4:
            run([compiler / "harbour", entry, "-q0", "-p"], root)
            ppo = (root / entry).with_suffix(".ppo").read_text()
            hits = re.findall(rf"\b{symbol}\s*\(", ppo, re.I)
            assert len(hits) == 2 and raw.count(symbol) == 1
            checks["ppo_calls"] = len(hits)
        if task["pair"] == 5:
            run([compiler / "harbour", entry, "-q0", "-gc3"], root)
            generated = (root / entry).with_suffix(".c")
            assert symbol.upper() not in generated.read_text()
            altered = raw.replace(".T.", ".F.")
            assert altered != raw
            (root / entry).write_text(altered)
            run([compiler / "harbour", entry, "-q0", "-gc3"], root)
            assert symbol.upper() in generated.read_text()
            checks["emission_negative_and_positive"] = True
        if task["pair"] == 6:
            original = next(p for p in root.glob("*.prg") if p.name != entry)
            original.write_text(original.read_text().replace(symbol, "Renomeada"))
            # Catch the Harbour runtime error so a noninteractive test can finish.
            caught = raw.replace(f"   OutStd( {symbol}()", "   BEGIN SEQUENCE WITH {|e| Break(e) }\n"
                                 "   OutStd( Renomeada()")
            caught = caught.replace("   RETURN", '   RECOVER\n      OutStd( "erro" )\n   END SEQUENCE\n   RETURN')
            (root / entry).write_text(caught)
            assert build() == "erro"
            (root / entry).write_text(caught.replace(symbol.upper(), "RENOMEADA"))
            assert build() == "7|7"
            checks["dynamic_rename_and_repair"] = True
        return checks


def api(package, keys):
    results = {}
    for key in sorted(keys):
        # Use only the copied client, toolchain and task tree.
        with subprocess.Popen([sys.executable, "-B", "tools/consult.py"], cwd=package,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
            def ask(op, **fields):
                proc.stdin.write(json.dumps(dict(id=1, op=op, **fields)) + "\n")
                proc.stdin.flush()
                return json.loads(proc.stdout.readline())

            try:
                opened = ask("open", root=f"tasks/{key}", project="projeto.hbp")
                assert opened["ok"] and opened["valid"], opened
                snap = opened["snapshot"]
                handle = opened["details"]
                raw = ask("detail", snapshot=snap, handle=handle)["response"]
                assert raw["modules"] == opened["modules"] and raw["compilerRevision"]
                other = ask("open", root=f"tasks/{key}", project="projeto.hbp", profile="own-worker")
                assert other["ok"] and other["valid"], other
                assert ask("detail", snapshot=other["snapshot"], handle=handle)["error"]["code"] == "snapshot_mismatch"
                entry = opened["modules"][0]
                src = (package / "tasks" / key / entry).read_bytes()
                at = src.index(b"OutStd")
                col = at - src.rfind(b"\n", 0, at)
                query = ask("resolve", snapshot=snap, file=entry,
                            line=1 + src.count(b"\n", 0, at), byteColumn=col)
                assert query["ok"] and query["source"]["start"] == at
                ref = ask("references", snapshot=snap, file=entry, name="Main")
                assert ref["ok"] and ref["declaration"]["source"]["file"] == entry
                updated = ask("update", snapshot=snap, changes=[
                    dict(file=entry, start=at, end=at + 6, expected="OutStd", text="OutErr")])
                assert updated["ok"] and updated["valid"] and updated["parent"] == snap
                assert ask("release", snapshot=snap)["ok"]
                assert ask("detail", snapshot=snap, handle=handle)["error"]["code"] == "expired_detail"
                assert (package / "tasks" / key / entry).read_bytes() == src
                results[key] = ["open", "resolve", "references", "update", "detail", "release"]
            finally:
                proc.stdin.close()
        assert proc.returncode == 0
    return results


def verify(package, arm, keys):
    files = manifest(package)
    assert not any(p.is_symlink() for p in package.rglob("*"))
    assert {p.name for p in (package / "tasks").iterdir()} == keys
    for key in keys:
        assert manifest(package / "tasks" / key) == manifest(HERE / "fixtures" / key)
    native = {"runtime/tree/bin/linux/gcc/harbour", "runtime/tree/bin/linux/gcc/hbmk2"}
    common = {"PROMPT.txt", "TASKS.md", "TOOLS.md"}
    extra = {"tools/consult.py", "tools/query.py", "runtime/tools/bindings",
             "runtime/tools/indexer", "runtime/syntax/bindings"}
    extra |= {f"runtime/tree/tests/ast/{name}.py" for name in AST}
    assert native | common <= files.keys()
    filters = ("tasks/", "runtime/tree/include/", "runtime/tree/lib/linux/gcc/")
    actual = {p for p in files if not p.startswith(filters)}
    assert actual == native | common | (extra if arm == "B" else set())
    assert not any(".git" in Path(p).parts for p in files)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", type=Path)
    args = parser.parse_args()
    tasks, gold = (load(HERE / path) for path in ("tasks.json", "GABARITO.json"))
    results = {}
    for arm in ("A", "B"):
        package = args.packages.resolve() / arm
        keys = expected_ids(arm, "full", tasks)
        before = verify(package, arm, keys)
        evidence = {key: native(package, tasks[key], key, gold[key]) for key in sorted(keys)}
        results[arm] = dict(native=evidence, api=api(package, keys) if arm == "B" else {})
        assert before == verify(package, arm, keys)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
