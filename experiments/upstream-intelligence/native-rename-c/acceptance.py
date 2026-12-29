"""Generate private inputs after freezing the package. The clients see no oracle."""
import hashlib
import json
from pathlib import Path
import random
import secrets
import subprocess
import sys

core = Path(__file__).resolve().parents[3]
area = Path(sys.argv[1])
seed = int(sys.argv[2]) if len(sys.argv) > 2 else secrets.randbits(48)
rng = random.Random(seed)
print(seed, flush=True)
work = area / str(seed)
project = work / "project"
project.mkdir(parents=True)
source = project / "unit.prg"
header = project / "transitive.ch"
(project / "outer.ch").write_text('#include "transitive.ch"\n')
client = work / "reader"
subprocess.run([core / "bin/linux/gcc/hbmk2", area / "current/lib/hbci/current/rename-client.prg",
                "-gtcgi", "-quiet", "-o" + str(client)], cwd=work, capture_output=True, check=True)
report = dict(seed=seed)


def hashes():
    return {p: hashlib.sha256(p.read_bytes()).digest() for p in work.rglob("*") if p.is_file()}


def run(*args, version="current", inject=None, patch=None, via=False, race=False):
    prefix = (area / version).resolve()
    state = work / version
    mounts = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
              "--tmpfs", core / "experiments", "--tmpfs", "/tmp", "--ro-bind", prefix, prefix,
              "--bind", work, work, "--setenv", "TMPDIR", "/tmp"]
    if inject:
        mounts += ["--setenv", "INJECT", inject]
    if patch:
        path = (prefix / "lib/hbci/current/preview.py").resolve()
        mutation = area / f"{seed}.py"
        assert path.read_text().count(patch[0]) == 1
        mutation.write_text(path.read_text().replace(*patch))
        mounts += ["--ro-bind", mutation, path]
    cli = prefix / "bin/hbci"
    command = ([client, cli, project, state, "review"] if via else
               [cli, "--project", project, "--state-dir", state, "--profile", "review"])
    before = hashes()
    p = subprocess.run([*mounts, "--", *command, *args], cwd=work, capture_output=True, timeout=120)
    assert p.stdout and p.returncode in (0, 3), (p.stderr, p.stdout)
    if not race and args[0] not in ("init", "index"):
        assert hashes() == before
    return json.loads(p.stdout)


def index(version="current"):
    run("init", "--file", source.name, "--replace", version=version)
    assert run("index", version=version)["summary"]["accepted"] == 1


def refuse(label, reason, *args, **options):
    reply = run(*args, **options)
    assert reply["decision"] == "refused" and not {"changes", "diff"} & reply.keys(), reply
    assert reason in str(reply), (label, reply)
    report[label] = reply


def name():
    return "V%08x" % rng.getrandbits(32)


a, b, x, y, constant, dest = [name() for _ in range(6)]
pad = rng.randrange(1, 10)
twin = name()
rule = f"#define {constant} 73\n#define {twin} 73\n"
header.write_text(rule)


def fixture(param, local):
    return ("\n" * pad + f'#include "outer.ch"\nFUNCTION {x}( {param} AS NUMERIC )\n'
            f'   LOCAL {local} := {param}\n   // ação {a} {b}\n'
            f'   RETURN {{ "café {a} {b}", {param} + {param}, {local} - {local}, {constant} }}\n'
            f'FUNCTION {y}( {a} )\n   LOCAL {b} := {a}\n   RETURN {a} + {b}\n').replace("\n", "\r\n").encode()


body = fixture(a, b)
source.write_bytes(body)
report.update(source=body.decode(), header=rule)
for version in ("base", "current", "fault"):
    index(version)
param = [source.name, str(pad+2), str(body.splitlines()[pad+1].index(a.encode())+1)]
local = [source.name, str(pad+3), "10"]
longer, shorter = name()+"Long", name()[:4]
for label, site, new, expected in (("parameter", param, longer, fixture(longer, b)),
                                    ("local", local, shorter, fixture(a, shorter))):
    query = ["rename-preview", "--at", *site, "--to", new]
    refuse("old_"+label, "expansão", *query, version="base")
    answer = run(*query)
    assert answer["decision"] == "preview" and len(answer["expansions"]) == 1, answer
    assert answer["runs"][-1]["input"] == hashlib.sha256(expected).hexdigest()
    assert run(*site, new, via=True)["diff"] == answer["diff"]
    scratch = area / (str(seed)+label)
    scratch.mkdir()
    target = scratch / source.name
    target.write_bytes(body)
    subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=answer["diff"].encode(),
                   cwd=scratch, check=True)
    assert target.read_bytes() == expected
    report[label] = answer

ask = ["rename-preview", "--at", *param, "--to"]
refuse("origin", "fechamento: pp-output", *ask, longer, version="fault", inject="pp-output")
refuse("activation", "compilador", *ask, constant)
refuse("collision", "Duplicate", *ask, b)
anchor = 'actual = collect("candidate", candidate)'
refuse("suppressed", "divergência", *ask, longer, patch=(anchor, "actual = neutral"))
left, right = f"{dest}, {b}".encode(), f"{b}, {dest}".encode()
assert fixture(dest, b).count(left) == 1
report["swapped_input"] = fixture(dest, b).replace(left, right).decode()
refuse("swapped", "divergência na recompilação: occurrences", *ask, dest,
       patch=(anchor, f"candidate = candidate.replace({left!r}, {right!r})\n        " + anchor))
report["changed_trigger"] = fixture(longer, b).replace(constant.encode(), twin.encode()).decode()
refuse("same_output", "expansão do PP alterada", *ask, longer,
       patch=(anchor, f"candidate = candidate.replace({constant.encode()!r}, {twin.encode()!r})\n        " + anchor))
hook = f'if stage == "baseline":\n            Path({str(header)!r}).write_text({rule.replace("73","74")!r})\n        runs.append(receipt)'
refuse("transitive", "dependência", *ask, longer, race=True, patch=("runs.append(receipt)", hook))
assert header.read_text() != rule and source.read_bytes() == body
header.write_text(rule)
index()
# Same PRG, only the transitive rule changes. One consumes the selected use.
for label, directive in (("indirect", f"#define {constant} {a}"),
                         ("unknown", f"#define {constant} ( 73 )"),
                         ("stringized", f"#xtranslate {a} + <v> => <\"v\">"),
                         ("related", f"#xtranslate {a} + <v> => <v>"),
                         ("activated_use", rule + f"#xtranslate {longer} + <v> => <v>")):
    header.write_text(directive+"\n")
    index()
    refuse(label, "PP", *ask, longer)
    report[label]["directive"] = directive
(area / f"{seed}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
