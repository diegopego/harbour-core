"""Exercise the installed CLI against original PRGs and two native providers."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

CORE = Path(__file__).resolve().parents[4]
TOOL = Path(__file__).resolve().parents[1]
area = Path(sys.argv[1]).resolve()
prefix = area / "prefix"
project = area / "project"
project.mkdir()
subprocess.run([sys.executable, "-B", TOOL / "install.py", "install",
                "--prefix", prefix, "--compiler-source", CORE], check=True, capture_output=True)


def cli(*args, root=project, profile="default"):
    run = subprocess.run([prefix / "bin/hbci", "--state-dir", area / "state", "--project", root,
                          "--profile", profile, *map(str, args)], check=False,
                         capture_output=True, timeout=180)
    assert run.returncode == 0, (args, run.stderr.decode())
    return json.loads(run.stdout)


def uses(build, name, **args):
    return cli("uses", "--name", name, "--build", build, "--details", **args)["rows"][0]


(project / "caller.prg").write_text("""PROCEDURE Demo()
   ? CycleProvider(), Embedded()
   RETURN

#pragma BEGINDUMP
#include "hbapi.h"
HB_FUNC( EMBEDDED ) { hb_retni( 7 ); }
#pragma ENDDUMP
""")
for name, value in (("first", 1), ("second", 2)):
    (project / f"{name}.c").write_text(
        '#include "hbapi.h"\n#include "cycle4.h"\n'
        f'HB_FUNC( CYCLEPROVIDER ) {{ hb_retni( {value} + OFFSET ); }}\n')
early, late = project / "early", project / "late"
early.mkdir()
late.mkdir()
(late / "cycle4.h").write_text("#define OFFSET 0\n")
libdir = CORE / "lib/linux/gcc"
modes = {}
for mode in range(4):
    profile = f"gc{mode}"
    args = dict(profile=profile)
    cli("init", "--file", "caller.prg", "--mode", mode, **args)
    indexed = cli("index", **args)
    assert indexed["summary"]["accepted"] == 1, indexed
    native = cli("observe-link", "--unit", "caller.prg", "--lib-dir", libdir,
                 "-I", early, "-I", late, "-I", CORE / "include", "--archive", "first.c", "--archive", "second.c",
                 "--reverse", **args)
    assert native["link_status"] == 0, native
    first = uses(native["build"], "CycleProvider", **args)
    second = uses(native["alternate"], "CycleProvider", **args)
    embedded = uses(native["build"], "Embedded", **args)
    assert first["link"]["selection"]["provider_source"] == "first.c", first
    assert second["link"]["selection"]["provider_source"] == "second.c", second
    assert embedded["conclusion"] == "implementation_c_proven", embedded
    provenance = cli("path", "--id", first["id"], "--build", native["build"], **args)["rows"][0]
    stages = {edge["phase"]: edge for edge in provenance["steps"]}
    generated = stages["c_generation"]["evidence"]
    assert generated["requested_mode"] == mode and generated["product"]["name"] == "caller.c", generated
    assert stages["native_source"]["evidence"]["provider_source"] == "first.c", stages
    assert stages["vm_execution"]["state"] == "missing", stages
    modes[profile] = dict(generated=generated, snapshot=indexed["snapshot"], first=first["link"]["selection"],
                          second=second["link"]["selection"], embedded=embedded["link"]["object_destination"])
missing = cli("observe-link", "--unit", "caller.prg", "--lib-dir", libdir, "-I", CORE / "include", profile="gc0")
assert missing["link_status"] != 0, missing
assert not uses(missing["build"], "CycleProvider", profile="gc0")["link"]["selection"]
core = dict(root=CORE, profile="core-fixtures")
cli("init", "--make", "rtl", "--file", "src/rtl/alert.prg", **core)
cli("index", **core)
alert = cli("observe-link", "--unit", "src/rtl/alert.prg", "--prove-source", **core)
observed = {name: uses(alert["build"], name, **core)["link"] for name in ("hb_ColorIndex", "hb_gtAlert")}
assert all(item["archive_candidates"] and item["selection"] for item in observed.values()), observed
for label, filename in (("hb_ColorIndex", "colorind.c"), ("hb_gtAlert", "gtfunc.c")):
    selection = observed[label]["selection"]
    proof = selection["provider_source_proof"]
    assert proof["state"] == "source_by_exact_make_replay" and Path(proof["file"]).name == filename, proof
    assert proof["object_sha256"] == selection["object_sha256"] and proof["line"] > 0, proof
(early / "cycle4.h").write_text("#define OFFSET 10\n")
old = cli("uses", "--unit", "caller.prg", "--name", "CycleProvider",
          "--build", first["link"]["build"], profile="gc3")
assert old["state"] == "current" and old["build"]["state"] == "desatualizado", old
history = cli("uses", "--unit", "caller.prg", "--name", "CycleProvider", "--snapshot", old["snapshot"],
              "--build", first["link"]["build"], profile="gc3")
assert history["rows"][0]["link"]["selection"], history
stale_path = cli("path", "--id", first["id"], "--build", first["link"]["build"], profile="gc3")
stale_link = next(edge for edge in stale_path["rows"][0]["steps"] if edge["phase"] == "linker_selection")
assert stale_link["state"] == "missing" and stale_link["reason"] == "build desatualizado", stale_path
observed_call = uses(alert["build"], "hb_ColorIndex", **core)
path = cli("path", "--id", observed_call["id"], "--build", alert["build"], **core)
assert any(edge["state"] == "selected" and edge["phase"] == "linker_selection"
           for edge in path["rows"][0]["steps"]), path

runtime_root = TOOL / "hbci_runtime/fixtures/runtime"
for unit in runtime_root.glob("*.prg"):
    (project / unit.name).write_bytes(unit.read_bytes())
(project / "candidate.prg").write_text("""#include "hbclass.ch"
CREATE CLASS Reserved
   METHOD Result() INLINE 99
ENDCLASS
""")
dynamic_args = dict(profile="runtime")
cli("init", "--file", "main.prg", "--file", "middle.prg", "--file", "leaf.prg",
    "--file", "classes.prg", "--file", "candidate.prg", "-I", CORE / "include", **dynamic_args)
static = cli("index", **dynamic_args)
assert static["summary"]["accepted"] == 5, static
call = cli("uses", "--name", "MyFunc", **dynamic_args)["rows"][0]
position = cli("path", "--at", *call["site"][:3], **dynamic_args)
assert position["rows"][0]["id"] == call["id"] and len(call["candidates"]) == 1, position
pcode = {edge["phase"]: edge for edge in position["rows"][0]["steps"]}
assert pcode["preprocessing"]["state"] == "static", pcode
assert pcode["pcode_emission"]["evidence"][0]["buffer_offset"] >= 0, pcode
assert pcode["pcode_final"]["evidence"][0]["opcode"] == "HB_P_PUSHFUNCSYM", pcode
(project / "chain.prg").write_text("""PROCEDURE Chain()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   ? a + 20
   RETURN
""")
chain_args = dict(profile="chain")
cli("init", "--file", "chain.prg", "--file", "middle.prg", "--file", "leaf.prg", **chain_args)
cli("index", **chain_args)
chain_call = cli("uses", "--name", "MyFunc", **chain_args)["rows"][0]
prg_link = cli("observe-link", "--unit", "chain.prg", "--harbour", "middle.prg",
               "--harbour", "leaf.prg", "--lib-dir", libdir, "-I", CORE / "include", **chain_args)
assert prg_link["link_status"] == 0, prg_link
prg_path = cli("path", "--id", chain_call["id"], "--build", prg_link["build"], **chain_args)
assert prg_path["rows"][0]["link"]["selection"]["language"] == "Harbour", prg_path
messages = cli("messages", "--unit", "classes.prg", "--name", "RESULT", "--project-candidates",
               "--candidate-limit", "1", **dynamic_args)
message = next(row for row in messages["rows"] if row["next_candidate_offset"] == 1)
page = cli("messages", "--id", message["id"], "--project-candidates",
           "--candidate-limit", "1", "--candidate-offset", "1", **dynamic_args)["rows"][0]
assert page["candidates_observed"] == message["candidates_observed"]
assert page["member_candidates"][0]["id"] != message["member_candidates"][0]["id"]
full = cli("messages", "--id", message["id"], "--project-candidates", **dynamic_args)["rows"][0]
assert "RESERVED" in {str(candidate["class_name"]).upper() for candidate in full["member_candidates"]}, full
message_path = cli("path", "--id", message["id"], **dynamic_args)["rows"][0]
assert message_path["steps"][-1]["state"] == "missing", message_path
limit_source = ['#include "hbclass.ch"',
                'FUNCTION ProbeDepth()', '   RETURN Depth104():Stress()']
for level in range(105):
    base = f" INHERIT Depth{level - 1}" if level else ""
    limit_source.extend((f"CREATE CLASS Depth{level}{base}", f"   METHOD Stress() INLINE {level}", "ENDCLASS"))
(project / "limit.prg").write_text("\n".join(limit_source) + "\n")
limit_args = dict(profile="limits")
cli("init", "--file", "limit.prg", "-I", CORE / "include", **limit_args)
assert cli("index", **limit_args)["summary"]["accepted"] == 1
deep, = cli("messages", "--name", "STRESS", "--candidate-limit", 1, **limit_args)["rows"]
assert deep["paths_truncated"] and deep["candidates_observed"] == 105, deep
assert deep["candidates_incomplete"] and deep["next_candidate_offset"] == 1, deep

(project / "reserve.prg").write_text('PROCEDURE Reserve()\n   ? hb_AtX( "A", "BA" )\n   RETURN\n')
reserve_args = dict(profile="reserve")
cli("init", "--file", "reserve.prg", **reserve_args)
assert cli("index", **reserve_args)["summary"]["accepted"] == 1
reserve = cli("observe-link", "--unit", "reserve.prg", "--lib-dir", libdir,
              "-I", CORE / "include", "--prove-source", **reserve_args)
assert reserve["link_status"] == 0, reserve
reserve_call = uses(reserve["build"], "HB_ATX", **reserve_args)["link"]
assert any(candidate["member"] == "hbregex.o" for candidate in reserve_call["archive_candidates"]), reserve_call
assert reserve_call["selection"]["member"] == "hbregex.o", reserve_call
assert reserve_call["selection"]["provider_source"].endswith("/src/rtl/hbregex.c"), reserve_call
assert reserve_call["selection"]["provider_line"] > 0, reserve_call

(project / "hybrid.ch").write_text("#command SHOW NATIVE <call> => ? <call>\n")
(project / "hybrid.prg").write_text(
    '#include "hybrid.ch"\nPROCEDURE Hybrid()\n   SHOW NATIVE PlannedNative()\n   RETURN\n')
(project / "planned.c").write_text('#include "hbapi.h"\nHB_FUNC( PLANNEDNATIVE ) { hb_retni( 27 ); }\n')
(project / "hybrid.hbp").write_text("hybrid.prg\nplanned.c\n")
hybrid = dict(profile="hybrid")
cli("init", "--hbp", "hybrid.hbp", "--hbmk2", CORE / "bin/linux/gcc/hbmk2",
    "--harbour-include", CORE / "include", **hybrid)
assert cli("index", **hybrid)["summary"]["accepted"] == 1
plan = cli("builds", "--details", **hybrid)["rows"][0]
assert {step["phase"] for step in plan["payload"]["native_commands"]} >= {"compile", "link"}, plan
planned = cli("observe-link", "--unit", "hybrid.prg", "--lib-dir", libdir, "--from-hbmk-plan", **hybrid)
assert planned["link_status"] == 0, planned
hybrid_site = [str(project / "hybrid.prg"), 3, 16]
hybrid_path = cli("path", "--at", *hybrid_site, "--build", planned["build"],
                  "--details", **hybrid)["rows"][0]
planned_call = hybrid_path["link"]
assert hybrid_path["site"][:3] == hybrid_site, hybrid_path
assert any(item["definition"] for item in hybrid_path["pp_origin"]["expansions"].values()), hybrid_path
assert any(node.get("file", "").endswith("/hybrid.ch") for node in hybrid_path["pp_origin"]["nodes"].values()), hybrid_path

assert planned_call["selection"]["provider_source"] == "planned.c", planned_call
assert planned_call["selection"]["provider_debug"]["state"] == "debug_line", planned_call

probe = cli("observe-runtime", "--allow-fixtures", root=CORE)
assert probe["execution"]["status"] == 0 and not probe["execution"]["stderr"], probe
lines = [line.split() for line in probe["execution"]["stdout"].splitlines()]
for expected in ("chain-middle-in 1", "chain-leaf 1 2", "chain-middle-out 2", "chain-main 1 2",
                 "chain 22", "mixed-capture 45 50", "captures 34 35 35", "macro 12 13 14", "macro-api 5", "scope 40 7",
                 "macro-private NVALUE", "execute constant 13", "execute constructed 14", "execute file 15",
                 "method Child.Result CHILD:RESULT", "method Parent.Result PARENT:RESULT",
                 "method Other.Result OTHER:RESULT", "method Parent.Result MIDDLE:RESULT",
                 "dispatch 31", "dispatch 12", "dispatch 11"):
    assert expected.split() in lines, (expected, lines)
for module in probe["virtual_programs"].values():
    assert module["registry"] == {"before": ".F.", "loaded": ".T.", "after": ".F."}, module
again = cli("observe-runtime", "--allow-fixtures", "--trace-vm", root=CORE)
assert again["vm_instrumentation"] and again["execution"]["status"] == 0, again
vm_sends = again["dispatch_paths"]
assert all(send["first_missing"] is None for send in vm_sends), vm_sends
assert [[entry["symbol"] for entry in send["vm_selections"]] for send in vm_sends] == [
    ["CHILD_RESULT", "__msgEvalInline"], ["__msgEvalInline"], ["__msgEvalInline"]], vm_sends
assert again["session"] != probe["session"] and again["virtual_programs"] == probe["virtual_programs"], again
assert again["execution"]["stdout"] == probe["execution"]["stdout"], again
# Replay only copies; the installed observation above was produced by the private VM.
from copy import deepcopy

sys.path.insert(0, str(TOOL / "hbci_runtime"))
from runtime_probe import attach_selections
from transport import Rejected

events = again["execution"]["stderr"].splitlines()
separate = cli("observe-runtime", "--allow-fixtures", "--trace-vm", root=CORE)
assert separate["session"] != again["session"]
assert separate["virtual_programs"] == again["virtual_programs"]
assert [path["runtime_instruction"] for path in separate["dispatch_paths"]] == [
    path["runtime_instruction"] for path in vm_sends]
foreign = separate["execution"]["stderr"].splitlines()
artifact = again["build"]["product"]["sha256"]
mutation_results = {}
for label, mutated in {
    "loss": events[:2] + events[3:],
    "duplicate": events[:2] + events[1:],
    "reorder": events[:1] + [events[2], events[1]] + events[3:],
    "mixed_session": events[:2] + [foreign[2]] + events[3:],
    "missing_end": events[:-1],
}.items():
    paths = deepcopy(probe["dispatch_paths"])
    before = deepcopy(paths)
    try:
        attach_selections(paths, "\n".join(mutated), again["vm_instrumentation"]["compiled_fixture"]["emission"],
                          again["session"], artifact)
    except Rejected as error:
        assert paths == before
        mutation_results[label] = str(error)
    else:
        raise AssertionError(f"VM accepted {label}")

send_call, = cli("uses", "--name", "__OBJSENDMSG", "--unit", "classes.prg", **dynamic_args)["rows"]
dispatches = probe["dispatch_paths"]
assert [send["entered"]["body_marker"] for send in dispatches] == [
    "Child.Result", "Other.Result", "Parent.Result"], dispatches
assert all(send["site"]["line"] == send_call["site"][1] for send in dispatches), dispatches
assert all(send["site"]["revision"] == hashlib.sha256((project / "classes.prg").read_bytes()).hexdigest()
           for send in dispatches), dispatches
assert [send["result"] for send in dispatches] == [31, 12, 11]
print(json.dumps(dict(modes=modes, missing=missing["link_status"], alert=observed,
                      current=old["build"]["state"], history=history["build"]["state"],
                      paths=dict(c=path, harbour=prg_path, message=message_path, invalidated=stale_path),
                      static=static, runtime=probe, repeat_ms=again["execution"]["ms"],
                      reserve=reserve_call, planned=dict(plan=plan["id"], call=planned_call, path=hybrid_path),
                      send_call=send_call, observed_vm=again, mutation_results=mutation_results,
                      vm_repeat=dict(session=separate["session"], artifact=separate["build"]["product"],
                                     execution_ms=separate["execution"]["ms"]), emission_path=position, class_limits={key: deep[key] for key in
                        ("paths_truncated", "candidates_observed", "candidates_incomplete", "next_candidate_offset")}), indent=2)
      .replace(str(area), "$AREA").replace(str(CORE), "$CORE"))
