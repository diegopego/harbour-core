"""Explicit runtime controls using only the original fixtures shipped with HBCI."""
from pathlib import Path
import os
import resource
import shutil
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
            require(file == "classes.prg" and ordinal.isdecimal() and line_number.isdecimal(),
                    "origem de envio inválida na fixture")
            pending = dict(id=f"{session}:send:{ordinal}", selector=selector, receiver=receiver,
                           site=dict(file=file, line=int(line_number), revision=fixture[file]["sha256"]),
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


def observe(root):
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
        for name in FIXTURES:
            shutil.copyfile(LAB / "fixtures/runtime" / name, folder / name)
        fixtures = {name: fingerprint(folder / name) for name in FIXTURES}
        command = [str(tools[0]), "-trace", "-run-", "-gtstd", "-ldflag=-Wl,-Map,fixture.map",
                   *FIXTURES[:-1], "-ofixture"]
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
        start = perf_counter()
        execution = subprocess.run(["./fixture"], cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                   capture_output=True, timeout=5, preexec_fn=limits)
        execution_ms = (perf_counter() - start) * 1000
        stdout = execution.stdout.decode("utf-8", "replace")
        stderr = execution.stderr.decode("utf-8", "replace")
        programs = {}
        for label in ("constant", "constructed", "file"):
            markers = {}
            for line in stdout.splitlines():
                fields = line.split(maxsplit=2)
                if len(fields) >= 2 and fields[1] == label and fields[0] in (
                        "source", "compile", "hrb", "loaded", "symbol", "execute", "unloaded"):
                    require(fields[0] not in markers, "marcador repetido na fixture HRB")
                    markers[fields[0]] = fields[2] if len(fields) == 3 else True
            source = fixtures["virtual_file.prg"]["sha256"] if label == "file" else markers.get("source")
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
                steps=[dict(phase=phase, value=value, state="fixture_observed" if value else "missing")
                       for phase, value in stages],
                first_missing=next((phase for phase, value in stages if not value), None))
        session = uuid.uuid4().hex
        return dict(scope="fixture_observed", session=session, checkout=revision,
                    core_sources=OFFICIAL, native_artifact_origin="local_existing",
                    tools=tool_ids, archives=loaded_archives, fixture=fixtures, recipe=command,
                    virtual_programs=programs, dispatch_paths=dispatch_paths(stdout, session, fixtures),
                    build=dict(product=product, map_sha256=sha(build_map.read_bytes()), ms=build_ms,
                               log=compiler_log.replace(scratch, "$AREA"), status=build.returncode),
                    execution=dict(argv=["./fixture"], stdin="empty", status=execution.returncode,
                                   stdout=stdout, stderr=stderr, ms=execution_ms))
