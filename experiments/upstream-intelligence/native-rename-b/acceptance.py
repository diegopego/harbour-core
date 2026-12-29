"""Generate the oracle outside the namespaces of the installed clients."""
from pathlib import Path
import hashlib
import json
import secrets
import subprocess
import sys

core = Path(__file__).resolve().parents[3]
area = Path(sys.argv[1]).resolve()
work = area / sys.argv[2]
project = work / "project"
project.mkdir(parents=True)
source = project / "fresh.prg"
header = project / "choice.ch"
header.write_text("#define ActivateSomething ExpandedName\n")
client = work / "client"
subprocess.run([core / "bin/linux/gcc/hbmk2", area / "current/lib/hbci/current/rename-client.prg",
                f"-o{client}", "-gtcgi", "-quiet"], check=True, cwd=work, capture_output=True)
result = {}
for variant in ("current", "fault"):
    release = (area / variant / "lib/hbci/current").resolve()
    meta = json.loads((release / "build/build.json").read_text())
    result[variant] = dict(release=release.name, abi=meta["observer_abi"], instrument=meta["instrument_sha256"],
                           compiler=meta["binaries"]["observed"]["sha256"])


def hashes():
    return {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in work.rglob("*") if f.is_file()}


def run(*args, profile="1", patch=None, inject=None, prg=False, changed=False, fault=False):
    prefix = area / ("fault" if inject or fault else "current")
    cli, state = prefix / "bin/hbci", work / prefix.name
    mounts = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
              "--tmpfs", core / "experiments", "--tmpfs", "/tmp",
              "--ro-bind", prefix, prefix, "--bind", work, work, "--setenv", "TMPDIR", "/tmp"]
    if patch:
        module = (prefix / "lib/hbci/current/preview.py").resolve()
        old, new = patch
        content = module.read_text()
        assert content.count(old) == 1
        mutation = area / "mutation.py"
        mutation.write_text(content.replace(old, new))
        mounts.extend(["--ro-bind", mutation, module])
    if inject:
        mounts.extend(["--setenv", "INJECT", inject])
    argv = [cli, "--project", project, "--state-dir", state, "--profile", profile, *args]
    if prg:
        argv = [client, cli, project, state, profile, *args]
    before = hashes()
    proc = subprocess.run([*mounts, "--", *argv], capture_output=True, cwd=work, timeout=120)
    assert proc.stdout and proc.returncode in (0, 3), (argv, proc.stderr, proc.stdout)
    value = json.loads(proc.stdout)
    if not changed and args[0] not in ("init", "index"):
        assert before == hashes(), argv
    return value


def index(profile="1", fault=False):
    run("init", "--file", source.name, "--warnings", profile, "--replace", profile=profile, fault=fault)
    summary = run("index", profile=profile, fault=fault)["summary"]
    assert summary["accepted"] == 1, summary


def reject(label, response, reason):
    assert response["decision"] == "refused" and "diff" not in response and "changes" not in response
    assert reason in json.dumps(response, ensure_ascii=False), (label, response)
    result[label] = response


def name():
    return "V" + secrets.token_hex(4)


a, b, x, y = name(), name(), name(), name()
longer, shorter = name() + "Long", "Q" + secrets.token_hex(1)


def fixture(param, local):
    return (f'#include "choice.ch"\nFUNCTION {x}( {param} AS NUMERIC )\n'
            f'   LOCAL {local} := {param}\n'
            f'   // café {a} {b}\n'
            f'   RETURN {{ "açúcar {a} {b}", {param} + {param}, {local} - {local} }}\n'
            f'FUNCTION {y}( {a} AS NUMERIC )\n   LOCAL {b} := {a}\n'
            f'   RETURN {a} + {b}\n').replace("\n", "\r\n").encode()


body = fixture(a, b)
source.write_bytes(body)
result.update(source=body.decode(), header=header.read_text())
param = [source.name, "2", str(body.splitlines()[1].index(a.encode()) + 1)]
local = [source.name, "3", "10"]
for profile in ("1", "3"):
    index(profile)
    for kind, site, new, expected in (("parameter", param, longer, fixture(longer, b)),
                                       ("local", local, shorter, fixture(a, shorter))):
        row, = run("declared-type", "--at", *site, profile=profile)["rows"]
        selector = ["--id", row["id"]] if kind == "local" else ["--at", *site]
        reply = run("rename-preview", *selector, "--to", new, profile=profile)
        assert reply["decision"] == "preview", reply
        assert [r["stage"] for r in reply["runs"]] == ["baseline", "neutral", "candidate"]
        assert reply["runs"][-1]["input"] == hashlib.sha256(expected).hexdigest()
        target = area / "patched.prg"
        target.write_bytes(body)
        subprocess.run(["patch", "--binary", "--batch", "--fuzz=0", target], cwd=area,
                       input=reply["diff"].encode(), capture_output=True, check=True)
        assert target.read_bytes() == expected
        via_client = run(*site, new, profile=profile, prg=True)
        assert via_client["diff"] == reply["diff"]
        result[kind + profile] = reply if profile == "1" else dict(ms=reply["ms"], edits=len(reply["changes"]))
        print(profile, kind, reply["ms"], flush=True)

ask = ["rename-preview", "--at", *param, "--to"]
for dest, reason in ((b, "Duplicate"), ("ActivateSomething", "expansão"), ("X\nY", "transporte"),
                     ("X/**/", "divergência"), ("Z" * 90, "truncado")):
    reject(dest, run(*ask, dest), reason)
assert run("rename", "--at", *param, "--to", longer)["rule"] == "authority.rebinding"
index(fault=True)
for label, event, reason in (("loss", "obligation", "fechamento: obligation"),
                             ("disabled", "disable-observer", "expressão sem resolução observada"),
                             ("binding", "bind", "fechamento: bind"),
                             ("coverage", "coverage", "cobertura do frontend")):
    reject(label, run(*ask, longer, inject=event), reason)
anchor = 'actual = collect("candidate", candidate)'
reject("no_candidate", run(*ask, longer, patch=(anchor, 'actual = neutral')), "divergência")
invoke = 'compile_pair(folder, stage, recipe, reference, content, stage != "baseline")'
reject("no_candidate_receipt", run(*ask, longer, patch=(invoke,
       '(neutral, runs[-1]) if stage == "candidate" else ' + invoke)), "recompilação independente ausente")
# Exchange two equal-width reads in the candidate fed to BOTH compilers.
dest = name()
left = f"{dest}, {b}".encode()
right = f"{b}, {dest}".encode()
assert fixture(dest, b).count(left) == 1
result["swap_input"] = fixture(dest, b).replace(left, right).decode()
reject("swap", run(*ask, dest, patch=(anchor, f'candidate = candidate.replace({left!r}, {right!r})\n        ' + anchor)),
       "divergência na recompilação: occurrences")
reject("owner", run(*ask, longer, patch=(anchor, anchor +
    '\n        actual["references"][0]["owner_id"] = actual["references"][-1]["owner_id"]')),
       "divergência na recompilação: occurrences")
for label, file in (("dependency", header), ("input", source), ("profile", next((work/"current").glob("*/project.json")))):
    original = file.read_bytes()
    change = ('''p.write_text(p.read_text().replace('"warnings":1', '"warnings":3'))''' if label == "profile"
              else 'p.write_bytes(p.read_bytes()+b"\\n")')
    hook = f'if stage == "baseline":\n            p = Path({str(file)!r})\n            {change}\n        runs.append(receipt)'
    try:
        response = run(*ask, longer, patch=("runs.append(receipt)", hook), changed=True)
        assert file.read_bytes() != original
        reject(label, response, "perfil" if label == "profile" else "dependência")
    finally:
        file.write_bytes(original)
    index()
old_id = run("declared-type", "--at", *param)["rows"][0]["id"]
for label, expr, reason in (("folded", f"IIf( .T., 42, {a} )", "IIf descartado"),
                            ("macro", f"&{a}", "macro"), ("capture", f"{{|| {a} }}", "captura"),
                            ("missing", "42", None)):
    source.write_text(f'// nova unidade\nFUNCTION {x}( {a} AS NUMERIC )\n RETURN {expr}\n')
    index()
    if label == "folded":
        result["folded_input"] = source.read_text()
        index(fault=True)
        reject("discard_loss", run(*ask, longer, inject="eliminated"), "fechamento: eliminated")
    answer = run(*ask, longer)
    if reason:
        reject(label, answer, reason)
    else:
        assert answer["decision"] == "preview" and len(answer["changes"]) == 1, answer
reject("stale_id", run("rename-preview", "--id", old_id, "--to", longer), "declaração ausente")
source.write_text(f"FUNCTION {x}()\n LOCAL {a}\n FOR EACH {a} IN {{ 1, 2 }}\n NEXT\n RETURN NIL\n")
index()
enum = run("rename-preview", "--at", source.name, "2", "8", "--to", longer)
assert enum["decision"] == "preview" and len(enum["changes"]) == 2, enum
result["enumerator"] = enum["diff"]
(work.parent / (work.name + ".json")).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
