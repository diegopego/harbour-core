#!/usr/bin/env python3
"""Consultar posições físicas no instantâneo publicado do Harbour."""
import argparse
import importlib.util
import json
from hashlib import sha256
from pathlib import Path
import sys

sys.dont_write_bytecode = True
LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
DATA = {
    "08": ("08-composite-origins", "1d62cc79f4790260d884154d699859aaf0fe954fa3ba7567d81455ee29d792ab"),
    "09": ("09-local-bindings", "c64b43f93f883b6c26bee8322b9a66820ef5a87cb5d8f2e1955b50ecd9f752b1"),
}
CONFIG_LIMIT = "configuracao_atual_nao_comprovada_perfil_historico"


class Insuficiente(ValueError):
    def __init__(self, motivo, **details):
        self.motivo = motivo
        self.details = details


def checkout_bytes(path):
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT):
        raise OSError("arquivo fora do checkout")
    return target.read_bytes()


def load_cases(spike, read):
    directory, expected = DATA[spike]
    path = LAB.parent.relative_to(ROOT) / directory / "results/observations.json"
    try:
        raw = read(path.as_posix())
        if sha256(raw).hexdigest() != expected:
            raise ValueError("hash do instantâneo")
        data = json.loads(raw)
        if data["schema"] != 1:
            raise ValueError("formato do instantâneo")
        cases = {}
        for case in data["cases"]:
            canonical = {key: value for key, value in case.items() if key != "integrity"}
            encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()
            if sha256(encoded).hexdigest() != case["integrity"]:
                raise ValueError("hash do perfil")
            key = (case["unit"], case["profile"])
            if key in cases:
                raise ValueError("perfil duplicado")
            cases[key] = case
        return cases.values()
    except (OSError, ValueError, KeyError, TypeError):
        raise Insuficiente("integridade_dos_dados", evidencia=spike) from None


def coords(raw, start):
    if raw is None:
        return {}
    return {"linha": raw.count(b"\n", 0, start) + 1,
            "coluna": start - raw.rfind(b"\n", 0, start)}


def span(raw, size, at, interval):
    if interval is not None:
        start, end = interval
        if 0 <= start < end <= size:
            return start, end
    else:
        if raw is None:
            raise Insuficiente("coordenada_historica_exige_bytes_exatos")
        line, col = at
        lines = raw.split(b"\n")
        if 1 <= line <= len(lines) and 1 <= col <= len(lines[line - 1].removesuffix(b"\r")):
            start = sum(len(row) + 1 for row in lines[:line - 1]) + col - 1
            return start, start + 1
    raise Insuficiente("posicao_invalida")


def fixture_dirs(spike):
    base = LAB.parent.relative_to(ROOT)
    yield base / DATA[spike][0] / "fixtures"
    if spike == "08":
        yield base / "07-declarations/fixtures"
        yield base / "02-pp-origin/fixtures"
    else:
        yield base / DATA["08"][0] / "fixtures"


class Sources:
    """Match paths and verify the bytes of the complete recorded file set."""

    def __init__(self, spike, case, read):
        self.paths, self.raw, self.issues = {}, {}, []
        self.files = case["files"]
        for name, meta in self.files.items():
            candidates = [name] if "/" in name else [
                (directory / name).as_posix() for directory in fixture_dirs(spike)]
            found = []
            for path in candidates:
                try:
                    found.append((path, read(path)))
                except OSError:
                    continue
            exact = [(path, raw) for path, raw in found
                     if len(raw) == meta["bytes"] and sha256(raw).hexdigest() == meta["sha256"]]
            if len(exact) == 1:
                self.paths[name], self.raw[name] = exact[0]
            else:
                path = found[0][0] if len(found) == 1 else name
                self.paths[name] = path
                reason = ("caminho_de_fixture_ambiguo" if len(exact) > 1 or len(found) > 1
                          else "arquivo_divergente" if found else "arquivo_indisponivel")
                self.issues.append({"arquivo": path, "papel": "unidade" if name == case["unit"]
                                    else "dependencia", "motivo": reason})

    def part(self, part, detail):
        view = {"valor": part["value"], "bytes_pp": part["pp_range"]}
        origin = part["origin"]
        if origin:
            name = origin["path"]
            start, end = origin["range"]
            raw = self.raw.get(name)
            meta = self.files[name]
            value = bytes.fromhex(origin["hex"])
            if not (0 <= start < end <= meta["bytes"] and meta["sha256"] == origin["sha256"]
                    and end - start == len(value) and (raw is None or raw[start:end] == value)):
                raise Insuficiente("coordenada_dos_dados_inconsistente", arquivo=name)
            position = coords(raw, start)
            if "line" in origin:
                if position and position["linha"] != origin["line"]:
                    raise Insuficiente("coordenada_dos_dados_inconsistente", arquivo=name)
                position.setdefault("linha", origin["line"])
            view["fisico"] = {"arquivo": self.paths[name], "bytes": [start, end], **position}
        else:
            view.update(fisico=None, motivo=part["reason"])
        if detail:
            view["nativo"] = {key: part[key] for key in ("root", "chain")}
        return view


def path_matches(spike, name, path):
    if name == path:
        return True
    return "/" not in name and any((directory / name).as_posix() == path
                                   for directory in fixture_dirs(spike))


def overlaps(parts, name, interval):
    if name is None:
        return []
    start, end = interval
    return [index for index, part in enumerate(parts) if (origin := part["origin"])
            and origin["path"] == name and start < origin["range"][1] and origin["range"][0] < end]


def observation(row, sources, detail, owner):
    origin = row["origin"]
    view = {"nome": origin.get("lexer_name"), "funcao": owner, "origem": origin["classification"],
            "fragmentos": [sources.part(part, detail) for part in origin["fragments"]]}
    if "access" in row:
        events = {event["id"] for event in row["events"]}
        events.update(link["resolution"] for link in row.get("fused_evidence", []))
        view.update(acesso=row["access"], eventos_de_resolucao=len(events), motivo_vinculo=row["reason"])
        if detail:
            view["eventos_nativos"] = row["events"]
            view["fusao_nativa"] = row.get("fused_evidence", [])
    else:
        view["categoria"] = row["category"]
    if detail:
        view["nativo"] = {"id": row["id"], "sequencia_pp": row["sequence"],
                          "identidade_pp": origin.get("identity"), "funcao": row["function"]}
    return view


def bindings(case, sources, args, point):
    if case["registry_only"]:
        raise Insuficiente("perfil_somente_registro_de_funcoes")
    declarations = {row["id"]: row for row in case["declarations"] if row["eligible"]}
    uses = case["uses"]
    owners = {row["id"]: row["registered_name"] for row in case["functions"] if row["accepted"]}
    coverage = {"exaustiva": False, "usos_sem_vinculo": sum(row["declaration"] is None for row in uses),
                "usos_sem_acesso": sum(row["access"] == "?" for row in uses),
                "usos_sem_localizacao_completa": sum(row["origin"]["classification"] in
                                                    ("parcial", "desconhecida") for row in uses),
                "declaracoes_sem_localizacao_completa": sum(row["origin"]["classification"] in
                    ("parcial", "desconhecida") for row in declarations.values())}
    hits, targets = [], {}
    for kind, rows in (("declaracao", declarations.values()), ("uso", uses)):
        for row in rows:
            matched = overlaps(row["origin"]["fragments"], *point)
            if not matched:
                continue
            target_id = row["id"] if kind == "declaracao" else row["declaration"]
            found = observation(row, sources, args.detail, owners.get(row["function"]))
            hits.append({"tipo": kind, "ocorrencia": found, "fragmentos_no_ponto": matched})
            if target_id is not None:
                if target_id not in targets:
                    target = declarations[target_id]
                    targets[target_id] = {
                        "alternativa": len(targets) + 1,
                        "declaracao": observation(target, sources, args.detail, owners[target["function"]]),
                    }
                hits[-1]["alternativa"] = targets[target_id]["alternativa"]
    if args.command == "uses":
        for target, group in targets.items():
            linked = [row for row in uses if row["declaration"] == target]
            group["usos"] = [observation(row, sources, args.detail, owners.get(row["function"]))
                             for row in linked]
            group["usos_expandidos"] = len(linked)
            group["intervalos_fisicos_distintos"] = len({
                (site["arquivo"], *site["bytes"]) for use in group["usos"]
                for part in use["fragmentos"] if (site := part["fisico"])})
            group["eventos_de_resolucao_distintos"] = len(
                {event["id"] for row in linked for event in row["events"]} |
                {link["resolution"] for row in linked for link in row.get("fused_evidence", [])})
    result = {"cobertura": coverage, "ocorrencias": hits, "vinculos": list(targets.values())}
    if not targets:
        reason = "vinculo_nao_comprovado" if hits else "sem_ocorrencia_observada"
        raise Insuficiente(reason, **result)
    if any("alternativa" not in hit for hit in hits):
        return {"status": "parcial", "motivo": "vinculo_nao_comprovado_em_alternativa", **result}
    return {"status": "observado", **result}


def function_origins():
    path = LAB.parent / DATA["08"][0] / "provenance.py"
    spec = importlib.util.spec_from_file_location("up08_provenance", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def functions(case, sources, args, point, origins):
    records = []
    unknown = 0
    for row in case["registrations"]:
        if not row["accepted"]:
            continue
        unknown += not row["synthetic"] and row["classification"] in ("parcial", "desconhecida")
        if args.command == "fun" and row["registered_name"].casefold() != args.name.casefold():
            continue
        parts = origins.fragments(case["nodes"], row["identity"], row["pp"]["value"].encode()) if row["pp"] else []
        if parts and origins.classification(parts) != row["classification"]:
            raise Insuficiente("classificacao_dos_dados_inconsistente")
        matched = overlaps(parts, *point)
        if args.command == "origin" and not matched:
            continue
        record = {"nome": row["registered_name"], "tipo": row["type"],
                  "sintetica": row["synthetic"], "origem": row["classification"],
                  "fragmentos": [sources.part(part, args.detail) for part in parts]}
        if args.command == "origin":
            record["fragmentos_no_ponto"] = matched
        if args.detail:
            record["nativo"] = {"id": row["id"], "pp": row["pp"], "identidade_pp": row["identity"],
                                "function_scope": row["function_scope"], "symbol_scope": row["symbol_scope"]}
            for fragment, part in zip(record["fragmentos"], parts, strict=True):
                fragment["nativo"]["arestas"] = [
                    {"id": identifier, "operando": operand, **case["nodes"][str(identifier)]}
                    for identifier, operand in part["chain"]
                ]
        records.append(record)
    result = {"cobertura": {"exaustiva": False, "declaracoes_explicitas_com_lacunas": unknown},
              "registros": records}
    if not records:
        raise Insuficiente("sem_registro_observado", **result)
    if any(record["origem"] in ("parcial", "desconhecida", "sintetica") for record in records):
        return {"status": "parcial", "motivo": "sem_origem_fisica_completa", **result}
    return {"status": "observado", **result}


def metadata(case, spike):
    types = (["registro-funcao", "origem-funcao"] if spike == "08" else
             ["registro-funcao-09"] if case["registry_only"] else ["vinculo-local", "acesso-local"])
    return {"evidencia": spike, "unidade": case["unit"], "perfil": case["profile"],
            "opcoes_registradas": case["options"], "tipos": types, "unidade_valida": case["valid"]}


def inspect_case(case, spike, args, unit, file, read, origins):
    context = metadata(case, spike)
    try:
        sources = Sources(spike, case, read)
        context["arquivos_registrados"] = ("divergentes_ou_indisponiveis" if sources.issues
                                          else "sha256_conferido")
        if sources.issues:
            context["divergencias"] = sources.issues
        if args.detail:
            context["manifesto"] = case["files"]
            context["revisao_do_conjunto"] = case["revision"]
            directory, digest = DATA[spike]
            context["dados"] = {
                "arquivo": (LAB.parent.relative_to(ROOT) / directory / "results/observations.json").as_posix(),
                "sha256": digest,
            }
        if not case["valid"]:
            raise Insuficiente("unidade_invalida_ou_sem_paridade")
        if sources.issues and not args.historical:
            raise Insuficiente("checkout_divergente_ou_indisponivel")
        if unit and unit not in (case["unit"], sources.paths[case["unit"]]):
            raise Insuficiente("unidade_fora_do_perfil")
        name = None
        position = None
        if file is not None:
            names = [name for name in case["files"] if path_matches(spike, name, file)]
            if len(names) != 1 or (file != names[0] and sources.paths[names[0]] != file):
                raise Insuficiente("arquivo_fora_do_perfil")
            name, = names
            position = span(sources.raw.get(name), case["files"][name]["bytes"], args.at, args.byte_range)
        if spike == "09":
            result = bindings(case, sources, args, (name, position))
        else:
            result = functions(case, sources, args, (name, position), origins)
        return {**context, **result}
    except Insuficiente as error:
        return {**context, "status": "insuficiente", "motivo": error.motivo, **error.details}


def normalize(value):
    path = Path(value)
    if path.is_absolute():
        try:
            return path.relative_to(ROOT).as_posix() if ".." not in path.parts else None
        except ValueError:
            return None
    return path.as_posix() if ".." not in path.parts else None


def query(args, read=checkout_bytes):
    answer = {"fonte": "instantaneo_publicado_08_09",
              "modo": "historico" if args.historical or args.command == "list" else "arquivos_do_checkout",
              "limite": CONFIG_LIMIT}
    spikes = ("08", "09") if args.command == "list" else (
        "09",) if args.command in ("bind", "uses") else ("08",)
    try:
        cases = [(spike, case) for spike in spikes for case in load_cases(spike, read)]
        file = normalize(args.file) if getattr(args, "file", None) else None
        unit = normalize(args.unit) if args.unit else None
        if (args.unit and unit is None) or (getattr(args, "file", None) and file is None):
            raise Insuficiente("caminho_fora_do_checkout")
        if unit:
            cases = [(spike, case) for spike, case in cases if path_matches(spike, case["unit"], unit)]
            if not cases:
                raise Insuficiente("unidade_fora_dos_dados")
        if file:
            cases = [(spike, case) for spike, case in cases if
                     any(path_matches(spike, name, file) for name in case["files"])]
            if not cases:
                raise Insuficiente("arquivo_fora_dos_dados")
        available = sorted({case["profile"] for _, case in cases})
        selected = [(spike, case) for spike, case in cases if not args.profile or args.profile == case["profile"]]
        if not selected:
            raise Insuficiente("perfil_ausente", perfis=available)
        if args.command == "list":
            return {**answer, "status": "observado", "escopos": [metadata(case, spike) for spike, case in selected]}
        origins = function_origins() if spikes == ("08",) else None
        profiles = [inspect_case(case, spike, args, unit, file, read, origins) for spike, case in selected]
        statuses = {profile["status"] for profile in profiles}
        status = next(iter(statuses)) if len(statuses) == 1 else "parcial"
        return {**answer, "status": status, "escopos": profiles}
    except Insuficiente as error:
        return {**answer, "status": "insuficiente", "motivo": error.motivo, **error.details}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {**answer, "status": "insuficiente", "motivo": "dados_inconsistentes"}


def location(parts):
    locations = []
    for part in parts:
        site = part["fisico"]
        if site:
            start, end = site["bytes"]
            label = site["arquivo"]
            if "linha" in site:
                label += ":" + str(site["linha"])
                if "coluna" in site:
                    label += ":" + str(site["coluna"])
            locations.append(f"{part['valor']} {label} [{start},{end})")
        else:
            locations.append(f"{part['valor']} ({part['motivo']})")
    return " + ".join(locations) or "sem fragmentos"


def human(answer, detail):
    yield f"{answer['status']} | {answer['fonte']} | {answer['modo']} | {answer['limite']}"
    if "motivo" in answer:
        yield answer["motivo"] + (f" ({', '.join(answer['perfis'])})" if "perfis" in answer else "")
    for scope in answer.get("escopos", []):
        yield (f"{scope['unidade']} / {scope['perfil']} [{scope['evidencia']}] "
               f"{scope.get('arquivos_registrados', '')} {scope.get('motivo', '')}").rstrip()
        if "status" not in scope:
            yield f"  {', '.join(scope['tipos'])} | válida={scope['unidade_valida']} | {' '.join(scope['opcoes_registradas'])}"
        for issue in scope.get("divergencias", []):
            yield f"  {issue['papel']} {issue['arquivo']}: {issue['motivo']}"
        for hit in scope.get("ocorrencias", []):
            row = hit["ocorrencia"]
            info = row.get("acesso", row.get("categoria"))
            matched = [row["fragmentos"][index] for index in hit["fragmentos_no_ponto"]]
            yield f"  {hit['tipo']} {info} {row['funcao']} | {location(matched)} → {hit.get('alternativa', 'sem vínculo')}"
        for link in scope.get("vinculos", []):
            row = link["declaracao"]
            yield f"  {link['alternativa']}. {row['funcao']} {row['categoria']} | {location(row['fragmentos'])}"
            for use in link.get("usos", []):
                yield f"     {use['acesso']} | {location(use['fragmentos'])}"
            if "usos" in link:
                yield (f"     {link['usos_expandidos']} usos expandidos | "
                       f"{link['intervalos_fisicos_distintos']} intervalos físicos | "
                       f"{link['eventos_de_resolucao_distintos']} eventos de resolução")
        for row in scope.get("registros", []):
            indices = row.get("fragmentos_no_ponto", range(len(row["fragmentos"])))
            parts = [row["fragmentos"][index] for index in indices]
            yield f"  {row['nome']} {row['tipo']} ({row['origem']}) | {location(parts)}"
        if "cobertura" in scope:
            yield "  cobertura limitada | " + ", ".join(f"{key}={value}" for key, value
                                                         in scope["cobertura"].items() if key != "exaustiva")
        if detail:
            yield json.dumps(scope, ensure_ascii=False, separators=(",", ":"))


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    for command, help_text in (
        ("list", "unidades, perfis e tipos de evidência"), ("bind", "vínculo no ponto"),
        ("uses", "usos ligados à declaração no ponto"), ("fun", "registro por nome"),
        ("origin", "inversa da origem física de nomes registrados"),
    ):
        sub = commands.add_parser(command, help=help_text, description=help_text)
        sub.add_argument("--profile", help="perfil publicado (padrão: todas as alternativas)")
        sub.add_argument("--json", action="store_true", help="saída estruturada em uma linha")
        sub.add_argument("--detail", action="store_true", help="inclui identificadores e manifesto nativos")
        if command != "list":
            sub.add_argument("--historical", action="store_true", help="permite consulta ao instantâneo divergente")
        else:
            sub.set_defaults(historical=True)
        if command == "fun":
            sub.add_argument("unit", help="unidade de compilação")
            sub.add_argument("name", help="nome registrado")
        else:
            sub.add_argument("--unit", help="restringe a unidade (útil para CH compartilhado)")
        if command in ("bind", "uses", "origin"):
            sub.add_argument("file", help="arquivo físico do checkout")
            where = sub.add_mutually_exclusive_group(required=True)
            where.add_argument("--at", nargs=2, type=int, metavar=("LINHA", "COLUNA"))
            where.add_argument("--bytes", dest="byte_range", nargs=2, type=int, metavar=("INÍCIO", "FIM"))
    return cli


def main(argv=None, read=checkout_bytes):
    args = parser().parse_args(argv)
    answer = query(args, read)
    if args.json:
        print(json.dumps(answer, ensure_ascii=False, separators=(",", ":")))
    else:
        print(*human(answer, args.detail), sep="\n")
    return 0 if answer["status"] == "observado" else 2


if __name__ == "__main__":
    raise SystemExit(main())
