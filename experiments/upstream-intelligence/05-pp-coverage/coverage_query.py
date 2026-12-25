"""Consultar ocorrências nativas no fluxo do pré-processador Harbour."""
import argparse
import json
from pathlib import Path, PurePosixPath
import string

from collect import compare


def checked(data):
    cases, reference = data["cases"], data["native"]
    if cases.keys() != reference.keys():
        raise ValueError("configurações divergentes entre índice e referência nativa")
    for label, case in cases.items():
        comparison = compare(case["records"], reference[label])
        if not comparison["same_sequence"] or comparison["duplicate_sequences"]:
            raise ValueError(f"índice incompleto ou divergente em {label}: {comparison}")
    return cases


def direct(cases, label, seq):
    case = cases.get(label)
    if case is None:
        return {"status": "insuficiente", "reason": "unidade_ou_perfil_ausente"}
    if case["status"]:
        return {"status": "insuficiente", "reason": "falha_de_processamento",
                "process_status": case["status"]}
    for row in case["records"]:
        if row["seq"] == seq:
            return {"case": label, "unit": case["unit"], "profile": case["profile"],
                    "revision": case["revision"],
                    "status": "vinculos" if row["origin"] else "insuficiente", **row}
    reason = ("sequencia_de_outro_tipo" if 1 <= seq <= case["public_token_count"]
              else "sequencia_fora_do_fluxo")
    return {"status": "insuficiente", "reason": reason}


def inverse_case(case, key):
    path, sha, interval = key["path"], key["sha256"], key["range"]
    context = {name: case[name] for name in ("unit", "profile", "revision")}
    gaps = sum(case["reasons"].values())
    result = {**context, "status": "insuficiente", "sequences": [], "count": 0,
              "may_miss_links": True, "unassigned_keywords": gaps,
              "native_keywords": len(case["records"])}
    if case["status"]:
        return {**result, "reason": "falha_de_processamento",
                "process_status": case["status"]}
    if case["input_kind"] == "buffer":
        return {**result, "reason": "entrada_em_memoria"}
    file = case["files"].get(path)
    if file is None:
        return {**result, "reason": "caminho_fora_da_configuracao"}
    if sha != file["sha256"]:
        return {**result, "reason": "revisao_errada", "observed_sha256": file["sha256"]}
    if interval[1] > file["bytes"]:
        return {**result, "reason": "intervalo_fora_do_arquivo"}

    sequences = [r["seq"] for r in case["records"] if r["origin"] == key]
    evidence = []
    if interval in case["input_ranges"].get(path, ()):
        evidence.append("intervalo_nativo_de_entrada")
    if interval in case.get("tested_ranges", {}).get(path, ()):
        evidence.append("intervalo_explicito_testado")
    if sequences or evidence:
        return {**result, "status": "vinculos" if sequences else "zero_observado",
                "sequences": sequences, "count": len(sequences), "may_miss_links": bool(gaps),
                "interval_evidence": evidence,
                "universe": "HB_PP_TOKEN_KEYWORD entregues nesta execução da configuração"}
    known = [*case["input_ranges"].get(path, ()), *case.get("tested_ranges", {}).get(path, ())]
    start, end = interval
    overlap = any(start < right and end > left for left, right in known)
    return {**result, "reason": "intervalo_nao_exato" if overlap else
            "intervalo_sem_evidencia_e_origem_perdida" if gaps else "intervalo_fora_do_dominio"}


def inverse(cases, path, sha, start, end, *, label=None):
    parsed = PurePosixPath(path)
    if (not parsed.parts or parsed.is_absolute() or ".." in parsed.parts
            or parsed.as_posix() != path or "\\" in path or any(ord(c) < 32 for c in path)):
        raise ValueError("use um caminho relativo completo e normalizado")
    if len(sha) != 64 or not set(sha) <= set(string.hexdigits.lower()):
        raise ValueError("use SHA-256 hexadecimal minúsculo")
    if not 0 <= start < end:
        raise ValueError("use um intervalo exato em bytes [início, fim)")
    key = {"path": path, "sha256": sha, "range": [start, end]}
    if label is None:
        matches = {name: inverse_case(case, key) for name, case in cases.items()}
    elif label in cases:
        matches = {label: inverse_case(cases[label], key)}
    else:
        matches = {label: {"status": "insuficiente", "reason": "unidade_ou_perfil_ausente"}}
    return {"physical_key": key, "configurations": matches,
            "scope": "Unidades, perfis e revisões ausentes ficam fora da medição."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    get = commands.add_parser("direct")
    get.add_argument("case")
    get.add_argument("seq", type=int)
    rev = commands.add_parser("inverse")
    rev.add_argument("path")
    rev.add_argument("sha256")
    rev.add_argument("start", type=int)
    rev.add_argument("end", type=int)
    rev.add_argument("--case")
    args = parser.parse_args()
    try:
        cases = checked(json.loads(args.index.read_bytes()))
        result = (direct(cases, args.case, args.seq) if args.command == "direct" else
                  inverse(cases, args.path, args.sha256, args.start, args.end, label=args.case))
    except (ValueError, KeyError, TypeError) as error:
        print(json.dumps({"status": "insuficiente", "error": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
