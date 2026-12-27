"""Explicit runtime controls using only the original fixtures shipped with HBCI."""
from pathlib import Path
import os
import re
import resource
import subprocess
import tempfile
from time import perf_counter
import uuid

from build import LAB, OFFICIAL, sha
from capture import fingerprint
from transport import require

FIXTURES = ("main.prg", "middle.prg", "leaf.prg", "classes.prg", "virtual_file.prg")


def limits():
    for kind, limit in ((resource.RLIMIT_CPU, 3), (resource.RLIMIT_AS, 256 << 20),
                        (resource.RLIMIT_FSIZE, 1 << 20), (resource.RLIMIT_CORE, 0)):
        resource.setrlimit(kind, (limit, limit))


def dispatch_paths(stdout, session, fixture):
    """Read the explicit synchronous brackets emitted by the reviewed fixture."""
    paths, pending = [], None
    for line in stdout.splitlines():
        fields = line.split()
        if not fields:
            continue
        marker = fields[0]
        if marker == "send-begin":
            require(pending is None and len(fields) == 6, "início de envio inválido na fixture")
            _, ordinal, file, line_number, receiver, selector = fields
            require(Path(file).name == "classes.prg" and ordinal.isdecimal() and line_number.isdecimal(),
                    "origem de envio inválida na fixture")
            pending = dict(id=f"{session}:send:{ordinal}", selector=selector, receiver=receiver,
                           site=dict(file="classes.prg", line=int(line_number), revision=fixture["classes.prg"]["sha256"]),
                           method_entries=[])
        elif marker == "method":
            require(pending is not None and len(fields) == 3, "entrada de método fora de envio")
            pending["method_entries"].append(dict(body_marker=fields[1], vm_frame=fields[2]))
        elif marker == "dispatch":
            require(pending is not None and len(fields) == 2, "retorno fora de envio")
            pending["result"] = int(fields[1])
        elif marker == "send-end":
            require(pending is not None and len(fields) == 2 and pending["id"].endswith(":" + fields[1])
                    and "result" in pending, "fim de envio inválido na fixture")
            entries = pending["method_entries"]
            pending["entered"] = entries[0] if entries else None
            pending["first_missing"] = "vm_dispatch_selection" if entries else "vm_body_entry"
            paths.append(pending)
            pending = None
    require(pending is None, "envio incompleto na fixture")
    return paths


def instrument_vm(root, folder):
    """Materialize only the VM translation unit and its instrumented include."""
    vm = root / "src/vm"
    entry = (vm / "hvmall.c").read_bytes()
    original = (vm / "hvm.c").read_bytes()
    hook = (folder / "vm-probe.inc").read_bytes()
    signature = b"void hb_vmSend( HB_USHORT uiParams )\n{"
    point = (b"      HB_TRACE_PRG( ( \"Calling: %s:%s\", hb_objGetClsName( pSelf ), pSym->szName ) );"
             b"\n\n      HB_VM_EXECUTE( pExecSym );")
    require(original.count(signature) == 1, "entrada hb_vmSend incompatível")
    lead, body = original.split(signature)
    require(body.count(point) == 1, "ramo de execução hb_vmSend incompatível")
    instrumented = lead + hook + b"\n" + signature + body.replace(
        point, b"      hbciSelected( pSym, pExecSym, &sStackState );\n" + point)
    vm_entry = b"void hb_vmExecute( const HB_BYTE * pCode, PHB_SYMB pSymbols )\n{\n"
    opcode = b"         case HB_P_PUSHFUNCSYM:\n"
    require(instrumented.count(vm_entry) == 1 and instrumented.count(opcode) == 1,
            "entrada de interpretação P-code incompatível")
    instrumented = instrumented.replace(hook + b"\n" + signature, signature)
    instrumented = instrumented.replace(vm_entry, hook + b"\n" + vm_entry +
                                        b"   const HB_BYTE * hbciCodeBase = pCode;\n")
    instrumented = instrumented.replace(opcode, opcode +
        b"            hbciPCode( pSymbols + HB_PCODE_MKUSHORT( &pCode[ 1 ] ),"
        b" HB_PCODE_MKUSHORT( &pCode[ 1 ] ), ( HB_SIZE ) ( pCode - hbciCodeBase ) );\n")
    (folder / "hvm.c").write_bytes(instrumented)
    (folder / "hvmall.c").write_bytes(entry)
    return dict(source=sha(original), translation_unit=sha(entry), hook=sha(hook),
                instrumented=sha(instrumented), site="hb_vmSend:after_resolution_before_execute")


def compile_observed_fixture(root, folder):
    """Compile the traced PRG with the observer and link that exact C product."""
    from live import invoke, recipe
    from queries import graph_nodes
    from transport import decode

    unit = folder / "classes.prg"
    config = recipe(folder, unit, [root / "include"], ["HBCI_TRACE_FIXTURE"], 0,
                    installation=LAB, cwd=folder)
    run_id = uuid.uuid4().hex
    events = folder / "compiler.tsv"
    products = folder / "observed"
    status, artifacts, argv, _ = invoke(config, config["compiler"]["path"], products, run_id, events)
    require(status.returncode == 0, status.stderr.decode("utf-8", "replace")[-2000:])
    stream = events.read_bytes()
    data = decode(stream, run_id, config, status.returncode)["evidence"]
    calls = [fact for fact in data["call_emissions"]
             if fact["final_offset"] is not None and data["symbols"][fact["symbol"]]["name"] == "__OBJSENDMSG"]
    require(len(calls) == 1 and "classes.c" in artifacts, "emissão única de __objSendMsg não encontrada")
    call, = calls
    symbol = data["symbols"][call["symbol"]]
    emission = dict(file="classes.prg", line=call["site"]["line"], column=call["site"]["column"],
                    source=sha(unit.read_bytes()), slot=symbol["slot"], symbol=symbol["name"],
                    pp_origin=call["origin"], emitted_offset=call["buffer_offset"],
                    final_offset=call["final_offset"])
    graph = {str(key): node for key, node in data["origin_graph"].items()}
    proof = dict(compiler_run=run_id, trace_sha256=sha(stream), compiler=config["compiler"]["sha256"],
                 command=[arg.replace(str(folder), "$AREA") for arg in argv],
                 c_product=sha(artifacts["classes.c"]), emission=emission,
                 origin=[dict(node, id=identity) for identity, node in
                         graph_nodes(graph, call["origin"])])
    return products / "classes.c", proof


def attach_selections(stdout_paths, stderr, emission, session, artifact):
    from vm_transport import decode_vm

    by_id = {int(path["id"].rsplit(":", 1)[1]): path for path in stdout_paths}
    require(len(by_id) == len(stdout_paths), "VM: envios duplicados na fixture")
    records = decode_vm(stderr, session, artifact, list(by_id))
    observations = {}
    for ordinal, path in by_id.items():
        events = [(kind, fields) for kind, send, fields in records
                  if send == ordinal and kind not in {"send-begin", "send-end"}]
        expected = ["pcode", *(kind for _ in path["method_entries"]
                                for kind in ("selection", "body", "frame"))]
        require(path["method_entries"] and [kind for kind, _ in events] == expected,
                "VM: correlação de seleção, corpo e frame incompleta")
        _, opcode = events[0]
        require(opcode == [emission["symbol"], str(emission["slot"]), str(emission["final_offset"])],
                "VM: P-code interpretado diverge do produto observado")
        selections = []
        for index, entry in enumerate(path["method_entries"]):
            select, body, frame = [fields for _, fields in events[1 + index * 3:4 + index * 3]]
            require(len(select) == 4 and select[0] == path["selector"].upper()
                    and select[2].isdecimal() and select[3].isdecimal()
                    and body == [entry["body_marker"]] and frame == [entry["vm_frame"]],
                    "VM: seleção, corpo ou frame divergente")
            selections.append(dict(symbol=select[1], class_id=int(select[2]),
                                   method_index=int(select[3]), entry=entry.copy()))
        observations[ordinal] = selections
    for ordinal, path in by_id.items():
        path.update(first_missing=None, vm_selections=observations[ordinal],
                    runtime_instruction=dict(opcode="HB_P_PUSHFUNCSYM", symbol=emission["symbol"],
                                             slot=emission["slot"], offset=emission["final_offset"]))


def observe(root, trace_vm=False):
    from workspace import release

    expected = release().get("runtime_fixtures", {})
    names = (*FIXTURES, "vm-probe.inc") if trace_vm else FIXTURES
    reviewed = {name: (LAB / "fixtures/runtime" / name).read_bytes() for name in names}
    require(all(sha(data) == expected.get(name) for name, data in reviewed.items()),
            "fixture de runtime diverge do manifesto da instalação")
    bin_dir = root / "bin/linux/gcc"
    tools = [bin_dir / name for name in ("hbmk2", "harbour")]
    require(all(path.is_file() for path in tools), "ensaio exige hbmk2 e harbour locais em bin/linux/gcc")
    env = dict(PATH=os.defpath, LC_ALL="C", TZ="UTC", TERM="dumb", GIT_OPTIONAL_LOCKS="0")
    # Verify the source tree separately from the pre-existing native artifacts.
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, env=env, capture_output=True,
                              check=True, timeout=10).stdout.decode().strip()
    check = subprocess.run(["git", "diff", "--quiet", OFFICIAL, "--", "src", "include", "config",
                            "utils/hbmk2", "Makefile"], cwd=root, env=env, timeout=10)
    require(check.returncode == 0, "fontes oficiais divergem da revisão suportada")
    tool_ids = {str(path): fingerprint(path) for path in tools}
    libdir = root / "lib/linux/gcc"
    archives = {path.name: fingerprint(path) for path in sorted(libdir.glob("*.a"))}
    require(archives, "archives locais do Harbour ausentes")
    with tempfile.TemporaryDirectory(prefix="hbci-runtime-", dir="/tmp") as scratch:
        folder = Path(scratch)
        env.update(HOME=scratch, TMPDIR=scratch, TMP=scratch, TEMP=scratch)
        for name, data in reviewed.items():
            (folder / name).write_bytes(data)
        fixtures = {name: fingerprint(folder / name) for name in FIXTURES}
        command = [str(tools[0]), "-trace", "-run-", "-gtstd", "-ldflag=-Wl,-Map,fixture.map",
                   *FIXTURES[:-1], "-ofixture"]
        vm_instrumentation = None
        if trace_vm:
            vm_instrumentation = instrument_vm(root, folder)
            generated, proof = compile_observed_fixture(root, folder)
            vm_instrumentation["compiled_fixture"] = proof
            command[command.index("classes.prg")] = str(generated)
            command.extend([f"-cflag=-I{root / 'src/vm'}", "hvmall.c"])
        start = perf_counter()
        build = subprocess.run(command, cwd=folder, env=env, capture_output=True, timeout=60,
                               stdin=subprocess.DEVNULL)
        build_ms = (perf_counter() - start) * 1000
        compiler_log = (build.stdout + build.stderr).decode("utf-8", "replace")
        require(build.returncode == 0, compiler_log[-4000:])
        product = fingerprint(folder / "fixture")
        build_map = folder / "fixture.map"
        require(build_map.is_file(), "mapa do ensaio ausente")
        loaded_archives = {}
        for line in build_map.read_text().splitlines():
            if line.startswith("LOAD "):
                path = Path(line[5:])
                if path.is_absolute() and path.parent.resolve() == libdir.resolve() and path.name in archives:
                    current = fingerprint(path)
                    require(current == archives[path.name], "archive alterado durante build")
                    loaded_archives[path.name] = current
        require(loaded_archives, "mapa sem archives do Harbour identificados")
        require(all(fingerprint(path) == tool_ids[str(path)] for path in tools), "ferramenta alterada")
        session = uuid.uuid4().hex
        env.update(HBCI_VM_SESSION=session, HBCI_VM_ARTIFACT=product["sha256"],
                   HOME="/fixture", TMPDIR="/fixture", TMP="/fixture", TEMP="/fixture")
        # The outer namespace isolates the network without configuring loopback.
        command_prefix = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
                          "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
                          "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
                          "--bind", scratch, "/fixture", "--chdir", "/fixture", "--"]
        start = perf_counter()
        execution = subprocess.run([*command_prefix, "./fixture"], cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                   capture_output=True, timeout=5, preexec_fn=limits)
        execution_ms = (perf_counter() - start) * 1000
        stdout = execution.stdout.decode("utf-8", "replace").replace(scratch + "/", "")
        stderr = execution.stderr.decode("utf-8", "replace")
        programs = {}
        for label in ("constant", "constructed", "file"):
            markers = {}
            for line in stdout.splitlines():
                fields = line.split(maxsplit=2)
                if len(fields) >= 2 and fields[1] == label and fields[0] in (
                        "source", "compile", "hrb", "loaded", "symbol", "execute", "unloaded",
                        "registry-before", "registry-loaded", "registry-after"):
                    require(fields[0] not in markers, "marcador repetido na fixture HRB")
                    markers[fields[0]] = fields[2] if len(fields) == 3 else True
            source = fixtures["virtual_file.prg"]["sha256"] if label == "file" else markers.get("source")
            for digest in (source, markers.get("hrb")):
                require(digest is None or re.fullmatch(r"[0-9a-f]{64}", digest), "hash incompleto na fixture HRB")
            producer = "HB_COMPILEBUF" if label == "file" else "HB_COMPILEFROMBUF"
            stages = [
                ("source", source), ("compilation", True if markers.get("compile") == ".T." else None),
                ("hrb", markers.get("hrb")), ("loading", True if markers.get("loaded") == ".T." else None),
                ("module_function_list", markers.get("symbol")), ("execution", markers.get("execute")),
                ("unload_return", markers.get("unloaded")),
            ]
            programs[label] = dict(
                source_id=f"fixture:{label}:{source}" if source else None,
                producer=producer, load_api="HB_HRBLOAD", load_mode="default",
                registry={phase: markers.get("registry-" + phase) for phase in ("before", "loaded", "after")},
                steps=[dict(phase=phase, value=value, state="fixture_observed" if value else "missing")
                       for phase, value in stages],
                first_missing=next((phase for phase, value in stages if not value), None))
        require(execution.returncode == 0, "fixture isolada falhou: " + stderr[-1500:])
        paths = dispatch_paths(stdout, session, fixtures)
        if trace_vm and execution.returncode == 0:
            emission = vm_instrumentation["compiled_fixture"]["emission"]
            require(all(path["site"]["line"] == emission["line"] and
                        path["site"]["revision"] == emission["source"] for path in paths),
                    "origem da ocorrência diverge da fixture executada")
            attach_selections(paths, stderr, emission, session, product["sha256"])
            vm_instrumentation["event_protocol"] = 1
        return dict(scope="fixture_observed", session=session, checkout=revision,
                    core_sources=OFFICIAL, native_artifact_origin="local_existing",
                    tools=tool_ids, archives=loaded_archives, fixture=fixtures,
                    recipe=[arg.replace(scratch, "$AREA") for arg in command],
                    virtual_programs=programs, dispatch_paths=paths, vm_instrumentation=vm_instrumentation,
                    build=dict(product=product, map_sha256=sha(build_map.read_bytes()), ms=build_ms,
                               log=compiler_log.replace(scratch, "$AREA"), status=build.returncode),
                    execution=dict(argv=["./fixture"], stdin="empty", isolation="unshare-user-net+bwrap-pid-mount",
                                   status=execution.returncode,
                                   stdout=stdout, stderr=stderr, ms=execution_ms))
