"""Harbour Code Intelligence. Consultas experimentais para o Codex."""
import argparse
from contextlib import closing
from types import SimpleNamespace
import json
import os
from pathlib import Path
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile

from build import LAB
from capture import fingerprint
import project
from inventory import scan
from queries import query
from transport import READABLE_ABIS, require
from workspace import choose, discover, identify, init, lock, prepare, read, release

HELP = {
    "product-provider": "Consultar seleção no link final por --build e --at ou --id",
    "registration": "Inspecionar envios, referências e declarações por origem, sem executar",
    "call-relations": "Consultar argumentos, formais, retornos e consumidores",
    "expression-origin": "Seguir expressão por posição física ou identidade",
    "declared-type": "Consultar o tipo explicitamente escrito na declaração",
    "audit": "Auditar chamadas físicas por --unit e --name, resposta integral",
    "rename-preview": "Prévia experimental com recompilação e vínculos",
    "rename": "Diagnosticar lacuna de revalidação de vínculos",
    "status": "Verificar atualidade, cobertura e recusas",
    "definition": "Consultar uma declaração ou o destino observado de uma ocorrência",
    "references": "Consultar referências locais de uma única declaração",
    "symbols": "Listar declarações de variáveis no recorte",
    "functions": "Listar funções e procedimentos com visibilidade",
    "callers": "Consultar usos inversos e respectivos estados de resolução",
    "callees": "Consultar usos emitidos pelas rotinas selecionadas",
    "uses": "Consultar chamadas e tomadas de referência",
    "captures": "Consultar capturas nativas em codeblocks",
    "variables": "Consultar declarações e decisões não lexicais do compilador",
    "fields": "Diagnosticar lacuna de classificação de alias",
    "messages": "Consultar seletores observados no compilador",
    "effects": "Diagnosticar lacuna de efeitos",
    "dispatch": "Relacionar ocorrências a uma sessão explícita",
    "value-flow": "Diagnosticar lacuna de pilha",
    "call-graph": "Explorar chamadores, chamados e impacto potencial",
    "path": "Percorrer evidências por posição ou identidade",
    "classes": "Diagnosticar lacuna de registro de classe",
    "dependencies": "Consultar dependências Harbour de uma unidade",
    "pp-origin": "Percorrer a origem de um resultado do PP",
    "pp-impact": "Consultar inclusões, expansões e chamadas de uma regra de CH",
    "pp-calls": "Consultar decisões de chamada com origem indireta",
    "rules": "Consultar transições e expansões de regras do PP",
    "includes": "Consultar cadeias e buscas observadas de headers",
    "impact": "Consultar dependentes observados e candidatos afetados por um documento",
    "builds": "Listar evidências de Make, hbmk2 e linkedição",
    "packages": "Consultar HBCs processados no planejamento oficial",
    "explain": "Consultar lacunas e proveniência da unidade",
}

REASONS = {
    "declaration_proven": "declaração comprovada pelo compilador",
    "local_compiler": "destino local associado à rotina pelo compilador",
    "external_candidate": "rotina pública candidata no recorte",
    "external_ambiguous": "múltiplas rotinas públicas candidatas no recorte",
    "external_unresolved": "nenhuma rotina pública candidata foi observada no recorte",
    "local_native_entry": "entrada local emitida sem associação comprovada a rotina Harbour",
    "runtime_dependent": "entrada adiada pelo compilador",
    "implementation_c_proven": "implementação C corroborada pelo objeto ou pelo contexto de link",
    "linker_selected": "implementação selecionada no contexto explícito de linkedição",
    "incomplete_origin": "origem física incompleta",
}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        print(json.dumps(dict(error="usage", reason=message), ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)


def parser():
    default = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "hbci"
    main = Parser(description=__doc__, epilog="Exemplo: hbci --project /src/core functions --name Alert")
    main.add_argument("--project", type=Path, default=Path.cwd(), help="raiz das fontes analisadas")
    main.add_argument("--state-dir", type=Path, default=default, help="base externa para dados por projeto")
    main.add_argument("--profile", help="perfil nomeado; seleção automática se único")
    actions = main.add_subparsers(dest="action", required=True)
    actions.add_parser("version", help="Mostrar versão e revisão do compilador")
    doctor = actions.add_parser("doctor", help="Verificar a instalação e, opcionalmente, SQLite")
    doctor.add_argument("--reference", type=Path, help="recibo externo de construção")
    doctor.add_argument("--integrity", action="store_true", help="executar integrity_check e foreign_key_check")
    doctor.add_argument("--inventory", action="store_true", help="incluir inventário passivo da raiz")
    inventory = actions.add_parser("inventory", help="Inventariar fontes e descobrir projetos sem executá-los")
    inventory.add_argument("--details", action="store_true", help="listar caminhos excluídos")
    setup = actions.add_parser("init", help="Criar perfil", epilog="Exemplo: hbci --profile core init --make core")
    setup.add_argument("--make", choices=("rtl", "core"), help="descobrir e capturar Make Linux/GCC")
    setup.add_argument("--hbp", help="selecionar descritor para captura hbmk2 explícita em index/update")
    setup.add_argument("--hbmk2", help="caminho do executável hbmk2 confiável")
    setup.add_argument("--harbour-include", help="diretório de headers Harbour para o planejamento")
    setup.add_argument("--package", action="append", default=[], help="HBC revisado oferecido à busca de hbmk2")
    setup.add_argument("--dir", dest="directory", action="append", default=[], help="diretório de PRGs do perfil direto")
    setup.add_argument("--file", action="append", default=[], help="unidade do perfil direto ou filtro Make")
    setup.add_argument("-I", dest="include", action="append", default=[], help="diretório de include em ordem")
    setup.add_argument("-D", dest="define", action="append", default=[], help="define de perfil direto")
    setup.add_argument("--without-c53", action="store_true", help="perfil direto -undef:HB_COMPAT_C53")
    setup.add_argument("--cwd", help="diretório de compilação relativo ao projeto")
    setup.add_argument("--warnings", type=int, choices=range(4), help="nível -w do perfil direto")
    setup.add_argument("--mode", type=int, choices=(0, 1, 2, 3), help="modalidade C de perfil direto")
    setup.add_argument("--replace", action="store_true", help="substituir a configuração do perfil")
    batch = actions.add_parser("index-projects", help="Indexar HBPs encontrados por família, com recusas independentes")
    batch.add_argument("--family", required=True, help="família conforme inventory")
    batch.add_argument("--except", dest="exclude", action="append", default=[], metavar="HBP",
                       help="excluir um projeto explicitamente")
    batch.add_argument("--hbmk2", help="executável hbmk2 confiável")
    batch.add_argument("--harbour-include", help="diretório de headers Harbour")
    batch.add_argument("--package", action="append", default=[], help="oferecer HBC revisado à busca de cada plano")
    for action in ("index", "update"):
        index = actions.add_parser(action, help="Publicar snapshot reaproveitando gerações atuais")
        index.add_argument("--details", action="store_true", help="métricas por unidade e diagnósticos")
    for action, help_text in HELP.items():
        command = actions.add_parser(action, help=help_text,
                                     epilog=f"Exemplo: hbci --project /src/core {action} --unit src/rtl/alert.prg")
        unit_options = ("--unit", "--header") if action == "impact" else ("--unit",)
        command.add_argument(*unit_options, help="caminho de unidade ou documento relativo ao projeto")
        command.add_argument("--name", help="nome observado, sem distinção de caixa")
        command.add_argument("--id", dest="identity", help="identidade opaca devolvida pela CLI")
        command.add_argument("--recipe", help="digest da receita local exibida em status")
        command.add_argument("--snapshot", type=int, help="snapshot histórico explícito")
        command.add_argument("--expect-snapshot", type=int, help="exigir snapshot atual na paginação")
        command.add_argument("--build", help="contexto de link observado neste snapshot")
        if action not in ("call-graph", "value-flow", "effects", "dispatch"):
            command.add_argument("--kind", choices=("call", "function_ref"), help="papel da ocorrência de função")
        if action in ("definition", "references", "path", "rename", "declared-type", "expression-origin", "call-relations", "registration", "product-provider", "rename-preview"):
            command.add_argument("--at", nargs=3, metavar=("ARQUIVO", "LINHA", "COLUNA"),
                                 help="posição física em bytes, com base 1")
        else:
            command.set_defaults(at=None)
        command.add_argument("--limit", type=int, default=25, help="tamanho da página (1–100)")
        command.add_argument("--offset", type=int, default=0, help="deslocamento no resultado observado")
        command.add_argument("--details", action="store_true", help="incluir proveniência e detalhes nativos")
        if action == "call-graph":
            command.add_argument("--direction", choices=("callers", "callees", "impact"), required=True)
            command.add_argument("--depth", type=int, default=1)
            command.add_argument("--edge-budget", type=int, default=10000)
        if action == "value-flow":
            command.add_argument("--direction", choices=("forward", "backward"), default="backward")
            command.add_argument("--value", help="ID de valor devolvido pela consulta sem --value")
            command.add_argument("--call-depth", type=int, default=4)
            command.add_argument("--depth", type=int, default=32)
            command.add_argument("--edge-budget", type=int, default=10000)
        if action in ("rename", "rename-preview"):
            command.add_argument("--to", required=True, help="novo identificador ASCII")
        if action == "dispatch":
            command.add_argument("--evidence", help="SHA256@arquivo de uma sessão confiada")
        if action == "effects":
            command.add_argument("--call-depth", type=int, default=4)
            command.add_argument("--effect", choices=("read", "write", "argument", "alias", "escape",
                                 "external", "unknown", "capture", "create", "pass", "store", "invoke", "call"))
            command.add_argument("--variable", help="filtrar pelo nome local ou destino")
            command.add_argument("--fresh", action="store_true", help="recalcular sem cache de resumos")
        if action == "messages":
            command.add_argument("--candidate-offset", type=int, default=0)
            command.add_argument("--candidate-limit", type=int, default=25)
            command.add_argument("--project-candidates", action="store_true")
        if action == "fields":
            command.add_argument("--alias", help="alias nominal ou número de área observado")
        if action == "pp-origin":
            command.add_argument("--node", type=int, required=True, help="origem devolvida por pp-calls")
        if action == "pp-impact":
            command.add_argument("--header", type=Path, required=True, help="caminho físico do header")
            command.add_argument("--line", type=int, required=True, help="linha da regra, base 1")
            command.add_argument("--column", type=int, help="coluna da regra em bytes, base 1")
        if action == "includes":
            command.add_argument("--header", type=Path, help="header relativo ao projeto ou absoluto")
            command.add_argument("--all", dest="all_openings", action="store_true",
                                 help="incluir aberturas repetidas e tentativas ausentes")
        if action == "explain":
            command.add_argument("--state", choices=REASONS, help="explicar estado de resolução")
    runtime = actions.add_parser("observe-runtime", help="Executar exclusivamente as fixtures distribuídas")
    runtime.add_argument("--allow-fixtures", action="store_true", required=True,
                         help="habilitar execução explícita das fixtures originais em área privada")
    runtime.add_argument("--trace-vm", action="store_true",
                         help="instrumentar o ponto de seleção de mensagens na VM privada da fixture")
    product = actions.add_parser("build-product", help="Construir HBP confiável e revisado sem executar")
    choice = product.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all-units", action="store_true", help="Observar todos os PRGs na mesma ligação")
    choice.add_argument("--unit", help="PRG consumidor")
    observe = actions.add_parser("observe-link", help="Executar ensaio C e link sem executar o produto")
    observe.add_argument("--unit", required=True, help="PRG indexado")
    observe.add_argument("--archive", nargs="+", action="append", default=[], metavar="C",
                         help="agrupar fontes C num archive, em ordem")
    observe.add_argument("--harbour", action="append", default=[], help="outra unidade indexada a ligar")
    observe.add_argument("--lib-dir", help="diretório das bibliotecas Core existentes")
    observe.add_argument("-I", dest="include", action="append", default=[], help="include C, em ordem")
    observe.add_argument("--prove-source", action="store_true",
                         help="reproduzir membros RTL sem DWARF pelo Make oficial e comparar bytes")
    observe.add_argument("--from-hbmk-plan", action="store_true",
                         help="usar insumos C e bibliotecas do plano hbmk2 Linux/GCC do snapshot")
    observe.add_argument("--reverse", action="store_true", help="observar também a ordem reversa dos archives")
    prune = actions.add_parser("prune", help="Descartar história antiga e recompactar o SQLite")
    prune.add_argument("--keep", type=int, required=True, help="snapshots a reter por perfil")
    reset = actions.add_parser("rebuild", help="Reconstruir índice incompatível ou corrompido")
    reset.add_argument("--replace-index", action="store_true", required=True,
                       help="autorizar substituição do índice e da história")
    return main


def doctor(args, area):
    import integrity
    import authority
    status = integrity.check(LAB.parents[2], args.reference) if args.reference else dict(installation="partial")
    authority.load()
    installed = release()
    manifest = json.loads((LAB / "build/build.json").read_text())
    require(manifest.get("observer_abi", 6) in READABLE_ABIS, "ABI do observador instalado incompatível")
    binary = {name: fingerprint(row["path"])["sha256"] == row["sha256"]
              for name, row in manifest["binaries"].items()}
    require(all(binary.values()), "compilador instalado não corresponde ao manifesto")
    require(sqlite3.sqlite_version_info >= (3, 37), "SQLite incompatível")
    optional = {tool: shutil.which(tool) for tool in ("clang", "readelf", "ar", "ld", "make", "hbmk2", "gcc")}
    local = args.project.resolve() / "bin/linux/gcc/hbmk2"
    answer = installed | status | dict(compilers=binary, optional=optional, database="absent",
                              hbmk2_checkout=str(local) if os.access(local, os.X_OK) and local.is_file() else None)
    if args.integrity and (area / "index.sqlite").is_file():
        with lock(area), closing(project.open_project(area)) as db:
            answer["database"] = dict(integrity=[r[0] for r in db.execute("PRAGMA integrity_check")],
                                      foreign_keys=[tuple(r) for r in db.execute("PRAGMA foreign_key_check")])
            require(answer["database"] == dict(integrity=["ok"], foreign_keys=[]), "índice SQLite inconsistente")
    return answer


def planned_builds(root, context, captures):
    builds = []
    for _, document in captures:
        inputs = ({p: row["sha256"] for p, row in document["files"].items()}
                  if document["origin"] == "hbmk2_planned"
                  else {str(root / p): sha for p, sha in context["make_files"].items()})
        builds.append(("make", document, inputs))
    return builds


def update(area, root, view, config, details):
    context, units = discover(root, config)
    cfgs, failures, captures, selected = prepare(area, root, config, context, units)
    def check_context():
        require(discover(root, config)[0] == context, "projeto mudou durante preparação")

    check_context()
    snapshot_context = dict(discovery=context, compiler_release=release()["release"], selection_counts=selected)
    builds = planned_builds(root, context, captures)
    if "hbmk" in config:
        snapshot_context["plans"] = [key for key, _ in captures]
    answer = project.update(area, str(root), view, cfgs, snapshot_context, failures,
                            before_publish=check_context, builds=builds)
    with closing(project.open_project(area)) as db:
        g = "SELECT generation FROM project_member WHERE snapshot=? AND generation IS NOT NULL"
        counts = {name: db.execute(f"SELECT count(*) FROM {table} WHERE generation IN ({g})",
                                   (answer["snapshot"],)).fetchone()[0]
                  for name, table in (("symbols", "declaration"), ("functions_and_scopes", "scope"),
                                     ("references", "reference"), ("relations", "invocation"),
                                     ("captures", "capture"), ("dependencies", "dependency"))}
        physical, participations = db.execute(f"SELECT count(DISTINCT file),count(*) FROM dependency "
                                              f"WHERE generation IN ({g}) AND lower(file) LIKE '%.ch'",
                                              (answer["snapshot"],)).fetchone()
    counts.update(selected)
    counts.update(ch_physical=physical, ch_participations=participations,
                  attempted=sum(row["result"] == "coletada" or row.get("cause") in ("compilador", "observador")
                                for row in answer["units"]))
    counts.update(accepted=answer["counts"].get("coletada", 0) + answer["counts"].get("reutilizada", 0),
                  refused=answer["counts"].get("recusada", 0), reused=answer["counts"].get("reutilizada", 0),
                  processed=len(cfgs),
                  collected=answer["counts"].get("coletada", 0))
    return dict(project=str(root), profile=view, snapshot=answer["snapshot"], coverage="partial", summary=counts,
                update_ms=answer["update_ms"], **(dict(refusal=selected["project_refusal"])
                if "project_refusal" in selected else {}), **(dict(units=answer["units"], discovery=context,
                capture_invocations=sum(len(p.get("invocations", [])) for _, p in captures)) if details else {}))


def prune(area, keep):
    require(keep >= 1, "--keep deve ser positivo")
    with closing(project.open_project(area)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TEMP TABLE dropping AS SELECT id FROM "
                   "(SELECT s.id,row_number() OVER (PARTITION BY r.view ORDER BY s.id DESC) AS ord "
                   "FROM project_snapshot s JOIN project_run r USING(id)) WHERE ord>? "
                   "AND id NOT IN (SELECT snapshot FROM project_head)", (keep,))
        removed = db.execute("SELECT count(*) FROM dropping").fetchone()[0]
        dropped_native = {Path(json.loads(row[0])["objects"][0]["cwd"]) for row in db.execute(
            "SELECT payload FROM build_evidence WHERE kind='native' AND snapshot IN dropping")}
        db.execute("DELETE FROM build_evidence WHERE snapshot IN dropping")
        db.execute("DELETE FROM project_member WHERE snapshot IN dropping")
        db.execute("DELETE FROM project_snapshot WHERE id IN dropping")
        db.execute("DELETE FROM project_run WHERE id NOT IN (SELECT id FROM project_snapshot)")
        db.execute("DELETE FROM active WHERE generation NOT IN "
                   "(SELECT generation FROM project_member WHERE generation IS NOT NULL)")
        db.execute("CREATE TEMP TABLE orphan AS SELECT id FROM generation WHERE id NOT IN "
                   "(SELECT generation FROM project_member WHERE generation IS NOT NULL)")
        dropped_runs = [row[0] for row in db.execute("SELECT id FROM orphan")]
        for table in ("capture", "reference", "declaration", "invocation", "scope", "position_gap", "missing", "dependency"):
            db.execute(f"DELETE FROM {table} WHERE generation IN orphan")
        db.execute("DELETE FROM generation WHERE id IN orphan")
        db.execute("DELETE FROM ticket WHERE id NOT IN (SELECT id FROM generation)")
        db.commit()
        retained = {str(row[0]) for row in db.execute("SELECT id FROM generation")}
        native = {Path(json.loads(row[0])["objects"][0]["cwd"]) for row in
                  db.execute("SELECT payload FROM build_evidence WHERE kind='native'")}
        db.execute("VACUUM")
    runs = area / "runs"
    for generation in dropped_runs:
        folder = runs / str(generation)
        if not runs.is_symlink() and folder.is_dir() and not folder.is_symlink():
            shutil.rmtree(folder)
    for folder in dropped_native - native:
        if (folder.parent == area and folder.name.startswith("bridge-") and
                folder.is_dir() and not folder.is_symlink()):
            shutil.rmtree(folder)
    return dict(snapshots_removed=removed, generations_retained=len(retained),
                index_bytes=(area / "index.sqlite").stat().st_size)


def rebuild(area, root, view, config):
    # Keep the old database and its products usable until the atomic switch.
    with tempfile.TemporaryDirectory(prefix="rebuild-", dir=area) as tmp:
        candidate = Path(tmp)
        context, units = discover(root, config)
        configs, refusals, captures, selected = prepare(area, root, config, context, units)
        prior = [int(p.name) for p in (area / "runs").glob("*") if p.name.isdecimal()]
        with closing(project.open_project(candidate, create=True)) as db:
            db.execute("INSERT INTO sqlite_sequence(name,seq) VALUES('ticket',?)", (max(prior, default=0),))
        snapshot_context = dict(discovery=context, compiler_release=release()["release"], selection_counts=selected)
        if "hbmk" in config:
            snapshot_context["plans"] = [key for key, _ in captures]
        def check_context():
            require(discover(root, config)[0] == context, "projeto mudou durante preparação")
        answer = project.update(candidate, str(root), view, configs, snapshot_context, refusals,
                                before_publish=check_context, builds=planned_builds(root, context, captures))
        destination = area / "runs"
        destination.mkdir(exist_ok=True)
        for folder in (candidate / "runs").glob("*"):
            folder.rename(destination / folder.name)
        (candidate / "index.sqlite").replace(area / "index.sqlite")
    return dict(snapshot=answer["snapshot"], profile=view, summary=answer["counts"])


def index_projects(area, root, args):
    descriptors = [row["path"] for row in scan(root)["descriptors"]
                   if row["type"] == "hbp" and row["family"] == args.family]
    require(descriptors, "família sem HBP; consulte hbci inventory")
    require(set(args.exclude) <= set(descriptors), "--except precisa indicar HBP da família selecionada")
    rows = []
    for path in descriptors:
        view = "hbp:" + path
        if path in args.exclude:
            rows.append(dict(path=path, state="excluded", reason="exclusão explícita"))
            continue
        settings = SimpleNamespace(hbp=path, hbmk2=args.hbmk2, harbour_include=args.harbour_include,
                                   package=args.package, make=None, file=[], directory=[], include=[], define=[],
                                   cwd=None, mode=None, profile=view, replace=False)
        try:
            with lock(area, writing=True, create=True):
                exists = (area / "project.json").exists() and view in read(area, root)["profiles"]
            if not exists:
                init(area, root, settings)
            with lock(area, writing=True):
                _, config = choose(read(area, root), view)
                expected = root / path
                require(config.get("hbmk", {}).get("descriptor") == str(expected),
                        "perfil de lote existente pertence a outra receita")
                if args.hbmk2:
                    require(Path(config["hbmk"]["binary"]) == Path(args.hbmk2).resolve(),
                            "perfil de lote existente usa outro hbmk2")
                if args.harbour_include:
                    require(Path(config["hbmk"]["include"]) == Path(args.harbour_include).resolve(),
                            "perfil de lote existente usa outro diretório de headers")
                if args.package:
                    require(config["hbmk"]["packages"] == [str(Path(p).resolve()) for p in args.package],
                            "perfil de lote existente usa outros HBCs; use uma área de estado independente")
                answer = update(area, root, view, config, True)
            counts = answer["summary"]
            conflicts = [dict(unit=row["unit"], cause=row["cause"], reason=row["diagnostic"]) for row in answer["units"]
                         if row["result"] == "recusada"]
            rows.append(dict(path=path, profile=view, snapshot=answer["snapshot"], counts=counts,
                             state="refused" if answer.get("refusal") or not counts["accepted"]
                             else "partial" if conflicts else "accepted",
                             reason=answer.get("refusal"), refusals=conflicts))
        except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
            rows.append(dict(path=path, profile=view, state="refused", reason=str(exc)))
    return dict(project=str(root), family=args.family, projects=len(descriptors), rows=rows)


def run(args):
    action = args.action
    if action == "version":
        installed = release()
        manifest = json.loads((LAB / "build/build.json").read_text())
        return {key: installed[key] for key in ("version", "compiler_revision", "release")} | dict(
            observer_abi=manifest.get("observer_abi", 6), readable_abis=READABLE_ABIS,
            compiler=manifest["binaries"]["observed"], instrument_sha256=manifest["instrument_sha256"])
    if action == "explain" and args.state:
        return dict(state=args.state, reason=REASONS[args.state])
    root = args.project.resolve()
    if action == "observe-runtime":
        from runtime_probe import observe

        return observe(root, args.trace_vm)
    area = identify(root, args.state_dir)
    if action == "inventory":
        return scan(root, args.details)
    require(not area.is_relative_to(root), "coloque --state-dir fora do projeto analisado")
    if action == "doctor":
        result = doctor(args, area)
        return result | (dict(inventory=scan(root)) if args.inventory else {})
    if action == "index-projects":
        require(args.profile is None, "o lote usa um perfil por HBP")
        return index_projects(area, root, args)
    if action == "init":
        args.profile = args.profile or "default"
        return init(area, root, args)
    writing = action in ("index", "update", "build-product", "observe-link", "prune", "rebuild")
    with lock(area, writing):
        data = read(area, root)
        if action == "prune":
            return prune(area, args.keep)
        view, config = choose(data, args.profile)
        if action in ("index", "update"):
            return update(area, root, view, config, args.details)
        if action == "rebuild":
            return rebuild(area, root, view, config)
        if action == "build-product":
            import product
            return product.collect(area, root, view, config, args.unit)
        if action == "observe-link":
            from bridge import investigate
            from workspace import contained
            require(all(shutil.which(t, path=os.defpath) for t in ("gcc", "clang", "ar", "ld", "readelf", "nm")),
                    "ensaio nativo exige GCC, Clang e binutils")
            with closing(project.open_project(area)) as db:
                snapshot = project.snapshot_of(db, str(root), view, None)
                require(snapshot, "perfil sem snapshot")
                current = json.loads(db.execute("SELECT context FROM project_run WHERE id=?",
                                                (snapshot,)).fetchone()[0])
                require(discover(root, config)[0] == current["discovery"] and
                        release()["release"] == current.get("compiler_release"), "perfil desatualizado")
                planned = None
                if args.from_hbmk_plan:
                    require("hbmk" in config and not (args.archive or args.harbour or args.include or args.reverse),
                            "--from-hbmk-plan requer perfil HBP e receita sem sobreposição manual")
                    from hbmk import native_replay
                    from bridge import LIBRARIES

                    record = db.execute("SELECT id,payload FROM build_evidence WHERE snapshot=? AND kind='make'",
                                        (snapshot,)).fetchone()
                    require(record is not None, "snapshot sem plano hbmk2")
                    plan = json.loads(record["payload"])
                    sources, cflags, libraries = native_replay(plan)
                    require(set(map(str, sources)) <= set(current["discovery"]["hbmk"]["inputs"]),
                            "plano nativo contém fontes C fora do inventário revisado")
                    require(set(libraries) <= set(LIBRARIES) | {"hbcpage", "hbcplr"},
                            "plano requer bibliotecas fora da receita nativa suportada")
                    planned = dict(id=record["id"], cflags=cflags, libraries=libraries, files=plan["files"])
            groups = [[contained(root, p) for p in group] for group in args.archive]
            harbour = [contained(root, p) for p in args.harbour]
            if planned:
                groups = [[source] for source in sources]
                unit_path = str(contained(root, args.unit))
                harbour = [contained(root, unit) for unit in plan["planned_units"] if unit != unit_path]
            libdir = (root / (args.lib_dir or "lib/linux/gcc")).resolve()
            require(libdir.is_dir(), "bibliotecas Core indisponíveis; use --lib-dir")
            identity, payload = investigate(area, snapshot, contained(root, args.unit), groups, root, libdir,
                                            harbour, args.reverse,
                                            [(root / p).resolve() for p in args.include], planned, args.prove_source)
            return dict(snapshot=snapshot, build=identity, alternate=payload.get("alternate"),
                        link_status=payload["link"]["status"], selected=len(payload["link"]["selected"]),
                        **(dict(diagnostic=payload["link"].get("diagnostic", "")[:2000])
                           if payload["link"]["status"] else {}))
        require(1 <= args.limit <= 100 and args.offset >= 0, "paginação fora do recorte")
        if action == "messages":
            require(1 <= args.candidate_limit <= 100 and args.candidate_offset >= 0,
                    "paginação de candidatos fora do recorte")
        if action == "pp-origin":
            require(args.unit and args.node > 0, "pp-origin requer --unit e --node positivo")
            require(args.snapshot is not None or args.expect_snapshot is not None,
                    "pp-origin requer --snapshot ou --expect-snapshot da consulta de origem")
        if action == "pp-impact":
            require(args.line > 0 and (args.column is None or args.column > 0), "posição física inválida")
        if args.identity and action != "builds":
            parts = args.identity.split(":", 2)
            require(len(parts) == 3 and parts[1].isdigit(), "identidade opaca inválida")
        if action in ("declared-type", "expression-origin", "call-relations", "registration", "rename-preview"):
            require(bool(args.at) != bool(args.identity) and not
                    (args.name or args.kind or args.build or args.snapshot or args.offset),
                    "use --at arquivo linha coluna ou --id do índice atual")
        if action == "product-provider":
            require(args.build and bool(args.at) != bool(args.identity) and not
                    (args.name or args.kind or args.snapshot or args.offset or args.recipe or args.unit),
                    "use --build SHA com --at arquivo linha coluna ou --id")
        if action == "audit":
            require(args.unit and args.name
                    and not (args.identity or args.recipe or args.build or args.kind or args.offset or args.snapshot
                             or args.limit != 25), "audit requer --unit e --name sem filtros ou paginação")
        if action == "rename":
            require(args.at and not (args.offset or args.unit or args.recipe or args.build or args.kind),
                    "use rename --at arquivo linha coluna --to destino sem filtros")
        if args.at:
            require(not args.identity and not args.name, "use um seletor entre --at, --id e --name")
        if action in ("definition", "references", "path", "rename", "declared-type", "expression-origin", "call-relations", "registration", "rename-preview"):
            require(args.at or args.identity or args.name, "use --at, --id ou --name")
        if action == "dispatch":
            require(args.name and not (args.identity or args.unit or args.recipe or args.build),
                    "dispatch requer --name no snapshot completo")
        if action in ("call-graph", "value-flow", "effects"):
            require(bool(args.name) != bool(args.identity), "use --name ou --id")
        if action in ("call-graph", "value-flow"):
            require(1 <= args.depth <= 64 and 1 <= args.edge_budget <= 100000, "limites do grafo inválidos")
        if action in ("value-flow", "effects"):
            require(0 <= args.call_depth <= 8, "limite de contexto inválido")
        if not (area / "index.sqlite").exists():
            return dict(project=str(root), profile=view, state="unknown", coverage="partial", rows=[],
                        reasons=["perfil sem índice; execute hbci index"])
        return query(area, root, view, config, args)


def interrupted(signum, frame):
    raise KeyboardInterrupt


def main():
    args = None
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGHUP, interrupted)
    try:
        args = parser().parse_args()
        result = run(args)
        if args.action == "product-provider":
            result.update(schema="hbci.product-provider", version=result.get("version", 1))
        if args.action == "registration":
            result.update(schema="hbci.registration", version=1)
        if args.action == "call-graph":
            result = {"schema": "hbci.call-graph", "version": 1, **result}
        if args.action == "audit":
            result.update(schema="hbci.audit", version=1)
            result.setdefault("gaps", ["profile.incomplete"])
        if args.action == "rename-preview":
            result.update(schema="hbci.rename-preview", version=1)
            result.setdefault("decision", "refused")
        if args.action == "rename":
            result.update(schema="hbci.rename", version=1)
            if "decision" not in result:
                result.update(decision="diagnostic", rule="profile.incomplete", location=args.at,
                              alternatives=[], evidence=result.get("diagnostics", []), action="Execute update.",
                              first_missing="Atualize o perfil e confira a receita e os arquivos.")
        if args.action == "dispatch":
            result = {"schema": "hbci.dispatch", "version": 1, **result}
        if args.action == "effects":
            result = {"schema": "hbci.effects", "version": 1, **result}
        if args.action == "value-flow":
            result = {"schema": "hbci.value-flow", "version": 1, **result}
        if args.action == "path":
            result = {"schema": "hbci.path", "version": 1, **result}
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        return 0
    except KeyboardInterrupt:
        return 130
    except sqlite3.Error as exc:
        print(json.dumps(dict(error="sqlite", reason=str(exc)), ensure_ascii=False), file=sys.stderr)
        return 4
    except (OSError, ValueError, KeyError, OverflowError, subprocess.SubprocessError) as exc:
        if getattr(args, "action", None) == "rename-preview":
            print(json.dumps(dict(schema="hbci.rename-preview", version=1, decision="refused", reason=str(exc))))
            return 3
        print(json.dumps(dict(error="operation", reason=str(exc)), ensure_ascii=False), file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
