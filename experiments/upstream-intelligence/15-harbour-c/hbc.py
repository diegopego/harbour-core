#!/usr/bin/env python3
"""Consulta local das etapas observadas entre Harbour e C."""
import argparse
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
RESULTS = LAB / "results"


def load(directory=RESULTS):
    raw = gzip.decompress((directory / "observations.json.gz").read_bytes())
    checksum = json.loads((directory / "repeat.json").read_bytes())["sha256"]
    return decode(raw, checksum)


def decode(raw, checksum):
    if sha256(raw).hexdigest() != checksum:
        raise ValueError("integridade_dos_resultados")
    data = json.loads(raw)
    if data["schema"] != 1:
        raise ValueError("esquema_desconhecido")
    return data


def failure(reason, **details):
    return dict(status="abstencao", reason=reason, **details)


def physical(use, unit, line, column):
    return any(point["path"] == unit and point["line"] == line
               and point["column"] <= column < point["column"] + (point["range"][1] - point["range"][0])
               for part in use["origin"]["fragments"] if (point := part["origin"]))


def fresh(case, root):
    unit_path = Path(case["path"])
    for name, metadata in case["files"].items():
        path = root / (unit_path if name == case["unit"] else Path(name))
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != metadata["sha256"]:
            return False
    return True


def candidates(data, row):
    if not row or not row["elf_symbol"] or row["elf_symbol"]["section"] != "UND":
        return []
    return [d for d in data["definitions"] if d["symbol"]["name"] == row["c_symbol"]
            and d["symbol"]["bind"] == "GLOBAL"]


def selection(data, case, row, name, possible):
    if not name:
        return failure("ligacao_nao_informada")
    link = data["links"].get(name)
    if link is None:
        return failure("ligacao_desconhecida")
    if not row or not row["elf_symbol"] or row["elf_symbol"]["section"] != "UND":
        return failure("sem_referencia_elf_externa")
    if link["status"]:
        return failure("ligacao_sem_executavel")
    if not link["map_present"]:
        return failure("mapa_ausente")
    obj = case["object"]
    if link["input_objects"].get(obj) != data["objects"][obj]["sha256"]:
        return failure("objeto_fora_da_ligacao")
    symbol = row["c_symbol"]
    claim = link["selected"].get(symbol)
    if not claim:
        return failure("selecao_sem_prova")
    if claim["symbol"] != symbol or claim["caller"] != obj or not all(
            claim.get(key) for key in ("trace_reference", "trace_definition", "map")):
        return failure("cadeia_do_linker_inconsistente")
    provider = claim["provider"]
    start, size, owner = claim["contribution"]
    if owner != provider or not start <= claim["address"] < start + size:
        return failure("contribuicao_do_mapa_inconsistente")
    if not all(any(line.endswith(suffix) for line in link["trace"]) for suffix in
               (f": {obj}: reference to {symbol}", f": {provider}: definition of {symbol}")):
        return failure("rastreio_inconsistente")
    archive = data["archives"].get(claim.get("archive"))
    if (not archive or provider != f"{archive['filename']}({claim.get('member')})"
            or claim["archive_sha256"] != archive["bytes"]["sha256"]
            or archive["filename"] not in link["command"]):
        return failure("arquivo_do_provedor_inconsistente")
    member = archive["members"].get(claim.get("member"))
    if not member or member["sha256"] != claim["object_sha256"]:
        return failure("membro_do_provedor_inconsistente")
    definitions = [d for d in possible if d["object"] == claim["member"]
                   and d["object_sha256"] == member["sha256"]]
    if len(definitions) != 1:
        return failure("definicao_sem_proveniencia")
    return dict(status="demonstrada", build=name, binary=link["binary"], evidence=claim,
                definition=definitions[0])


def current_definition(definition, root):
    path = root / definition["source"]
    return path.is_file() and sha256(path.read_bytes()).hexdigest() == definition["source_bytes"]["sha256"]


def stages(data, case, use, build=None, root=None):
    table = case.get("generated")
    slot = use.get("table_slot")
    row = table["rows"][slot] if table and slot is not None else None
    possible = candidates(data, row)
    selected = selection(data, case, row, build, possible)
    if root is not None:
        possible = [item for item in possible if current_definition(item, root)]
        if selected["status"] == "demonstrada" and selected["definition"] not in possible:
            selected = failure("revisao_da_definicao_divergente")
    elf = (dict(symbol=row["elf_symbol"], relocation=row["relocation"], object=case.get("object"))
           if row and row["elf_symbol"] else failure("sem_referencia_elf_comprovada"))
    return dict(occurrence=use, generated=row or failure("sem_entrada_c_comprovada"),
                elf=elf, candidates=possible, selection=selected)


def use_at(data, unit, profile, line, column, build=None, revision=None, root=None):
    entries = [case for case in data["cases"] if unit in (case["path"], case["unit"])]
    if not entries:
        return failure("unidade_desconhecida")
    matches = [case for case in entries if case["profile"] == profile]
    if len(matches) != 1:
        return failure("perfil_desconhecido_ou_ambiguo")
    case = matches[0]
    if not case["valid"]:
        return failure("unidade_invalida", diagnostic=case["diagnostic"], runs=case["runs"])
    if (revision is not None and revision != case["revision"]) or (root is not None and not fresh(case, root)):
        return failure("revisao_divergente")
    matches = [u for u in case["uses"] if physical(u, case["unit"], line, column)]
    if len(matches) != 1:
        return failure("ocorrencia_ausente_ou_ambigua", matches=len(matches))
    return dict(status="observada", unit=case["path"], profile=profile, revision=case["revision"],
                **stages(data, case, matches[0], build, root))


def inverse(data, source, line, build, root=None):
    if build not in data["links"]:
        return failure("ligacao_desconhecida")
    defs = [d for d in data["definitions"] if d["source"] == source and d["invocation"]["line"] == line]
    if len(defs) != 1:
        return failure("definicao_ausente_ou_ambigua")
    definition = defs[0]
    if root is not None and not current_definition(definition, root):
        return failure("revisao_da_definicao_divergente")
    declarations, calls, references, withheld = {}, [], [], []
    for case in data["cases"]:
        if not case["valid"] or "generated" not in case:
            continue
        for use in case["uses"]:
            if use.get("table_slot") is None:
                continue
            row = case["generated"]["rows"][use["table_slot"]]
            possible = candidates(data, row)
            if definition not in possible:
                continue
            if case.get("object") not in data["links"][build]["input_objects"]:
                continue
            if root is not None and not fresh(case, root):
                withheld.append(dict(unit=case["path"], reason="revisao_divergente"))
                break
            selected = selection(data, case, row, build, possible)
            if selected["status"] != "demonstrada":
                withheld.append(dict(unit=case["path"], reason=selected["reason"]))
                continue
            if selected["definition"] != definition:
                continue
            key = case["path"], case["profile"], row["slot"]
            declarations[key] = dict(unit=case["path"], profile=case["profile"], slot=row["slot"],
                                     declarations=row["declarations"])
            record = dict(unit=case["path"], profile=case["profile"], occurrence=use)
            if use["kind"] == "referencia":
                references.append(record)
            elif use["kind"] in ("expressao", "comando"):
                calls.append(record)
    declaration_rows = [dict(entry, declarations=[d for d in entry["declarations"]
                        if d["macro"] == "HB_FUNC_EXTERN"]) for entry in declarations.values()]
    return dict(status="abstencao" if withheld else "observada", definition=definition, build=build,
                counts=dict(definicoes_c=1, declaracoes_c_gerado=sum(len(d["declarations"]) for d in declaration_rows),
                            declaracoes_harbour=0, chamadas=len(calls), referencias=len(references)),
                generated_declarations=declaration_rows, calls=calls, references=references, withheld=withheld)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    forward = sub.add_parser("use")
    forward.add_argument("unit")
    forward.add_argument("--profile", required=True)
    forward.add_argument("--at", nargs=2, type=int, required=True, metavar=("LINE", "COLUMN"))
    forward.add_argument("--build")
    forward.add_argument("--revision")
    reverse = sub.add_parser("inverse")
    reverse.add_argument("source")
    reverse.add_argument("--line", type=int, required=True)
    reverse.add_argument("--build", required=True)
    args = parser.parse_args()
    try:
        data = load()
        if args.mode == "use":
            result = use_at(data, args.unit, args.profile, *args.at, args.build, args.revision, ROOT)
        else:
            result = inverse(data, args.source, args.line, args.build, ROOT)
    except (OSError, ValueError, RuntimeError) as error:
        result = failure("dados_indisponiveis_ou_invalidos", message=str(error))
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return int(result["status"] == "abstencao")


if __name__ == "__main__":
    sys.exit(main())
