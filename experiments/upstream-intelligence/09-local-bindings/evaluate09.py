"""Independent byte-coordinate oracle, mutation and regression evaluation."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import shutil

from provenance import fragments
from bindings import query

LAB = Path(__file__).resolve().parent
SLOTS = {
    "FIRST": ("PARAMETER", (16, 17), [((23, 24), "W"), ((28, 29), "R"), ((44, 45), "R")]),
    "UP09_B": ("LOCAL", (74, 75), [((79, 80), "W"), ((97, 98), "R")]),
}
ALERT = [
    ("ALERT", "PARAMETER", (765, 773),
     [((1044, 1052), "R"), ((1085, 1093), "W"), ((1106, 1114), "R"), ((2062, 2070), "R")]),
    ("HB_ALERT", "LOCAL", (2330, 2338),
     [((2658, 2666), "W"), ((2717, 2725), "RW"), ((2845, 2853), "W"), ((2952, 2960), "W"),
      ((3112, 3120), "W"), ((4084, 4092), "R")]),
    ("ALERT", "LOCAL", (808, 818),
     [((1267, 1277), "W"), ((1404, 1414), "W"), ((2096, 2106), "R")]),
    ("HB_ALERT", "LOCAL", (2348, 2358),
     [((3289, 3299), "W"), ((3426, 3436), "W"), ((4118, 4128), "R")]),
]


def rename_slots(raw):
    renamed = bytearray(raw)
    for start, before, after in [(16, b"x", b"y"), (23, b"X", b"Y"), (28, b"x", b"y"), (44, b"x", b"y")]:
        assert raw[start:start + 1] == before
        renamed[start:start + 1] = after
    return bytes(renamed)


def coordinates(record, path):
    return tuple(tuple(part["origin"]["range"]) for part in record["origin"]["fragments"]
                 if part["origin"] and part["origin"]["path"] == path)


def owners(case):
    return {row["id"]: row["registered_name"] for row in case["functions"] if row["accepted"]}


def grade(case, expected):
    unit = case["unit"]
    function_names = owners(case)
    declaration_results, use_results = [], []
    oracle_sites, target_ids = set(), set()
    for owner, category, site, uses in expected:
        matches = [item for item in case["declarations"] if coordinates(item, unit) == (site,)]
        target = matches[0] if len(matches) == 1 else None
        correct = (target and target["eligible"] and target["category"] == category
                   and function_names.get(target["function"]) == owner)
        ident = target["id"] if correct else None
        if ident is not None:
            target_ids.add(ident)
        declaration_results.append({"range": site, "owner": owner, "category": category, "id": ident,
                                    "origin": "acerto" if target else "falta" if not matches else "ambigua",
                                    "result": "acerto" if correct else "erro" if matches else "falta"})
        for site_use, role in uses:
            oracle_sites.add(site_use)
            found = [item for item in case["uses"] if coordinates(item, unit) == (site_use,)]
            record = found[0] if len(found) == 1 else None
            if record is None:
                missing = "ambigua" if found else "falta"
                use_results.append(dict(range=site_use, expected=role, declaration=ident, binding=missing,
                                        access=missing, origin=missing, sequences=[r["sequence"] for r in found]))
                continue
            actual = record["declaration"]
            binding = "desconhecido" if actual is None else "acerto" if actual == ident else "erro"
            access = "desconhecido" if record["access"] == "?" else "acerto" if record["access"] == role else "erro"
            use_results.append(dict(range=site_use, expected=role, declaration=ident, binding=binding,
                                    access=access, origin="acerto", sequence=record["sequence"],
                                    line=record["origin"]["fragments"][0]["origin"]["line"],
                                    actual_declaration=actual, actual_access=record["access"],
                                    expression=record["id"], events=record["events"]))
    extras = [item["sequence"] for item in case["uses"]
              if item["declaration"] in target_ids and coordinates(item, unit) not in {(site,) for site in oracle_sites}]
    return {"declarations": declaration_results, "uses": use_results, "extra_use_sequences": extras,
            "declaration_counts": dict(Counter(row["result"] for row in declaration_results)),
            "counts": {key: dict(Counter(row[key] for row in use_results))
                       for key in ("binding", "access", "origin")}}


def run_fixture(folder, old):
    marker = b"11,20"
    output = {}
    for name, source in [("original", "inputs"), ("renomeado", "renamed")]:
        working = folder / source
        shutil.copyfile(LAB / "fixtures/driver.prg", working / "driver.prg")
        (working / "objects").mkdir()
        command = [old.ROOT / "bin/linux/gcc/hbmk2", "driver.prg", "slots.prg", "-quiet",
                   "-gtstd", "-workdir=" + str(working / "objects"), "-o" + str(working / "runtime")]
        compiled = old.run(command, working, check=False)
        assert compiled.returncode == 0, (compiled.stdout, compiled.stderr)
        executed = old.run([working / "runtime"], working)
        assert executed.stdout == marker, executed.stdout
        output[name] = {"status": executed.returncode, "stdout": executed.stdout.decode(),
                        "compiler": "hbmk2 / Harbour do build local"}
    return output


def regression(case):
    previous = LAB.parent / "08-composite-origins/results/observations.json"
    baseline, = [row for row in json.loads(previous.read_bytes())["cases"]
                 if row["unit"] == case["unit"] and row["profile"] == "original"]
    registered = [row for row in case["functions"] if row["accepted"]]
    assert len(registered) == 33 and sum(not row["synthetic"] for row in registered) == 32
    assert [(row["id"], row["registered_name"], row["synthetic"]) for row in registered] == [
        (row["id"], row["registered_name"], row["synthetic"]) for row in baseline["registrations"]]
    for row, old in zip(registered, baseline["registrations"], strict=True):
        if not row["synthetic"]:
            observed = row["origin"]
            expected = fragments(baseline["nodes"], old["identity"], old["pp"]["value"].encode())
            assert observed["sequence"] == old["pp"]["sequence"]
            assert observed["classification"] == old["classification"]
            assert [{**part, "origin": {k: v for k, v in part["origin"].items() if k != "line"}}
                    for part in observed["fragments"]] == expected
    selected, = [row for row in registered if row["registered_name"] == "HBGETLIST_READMODAL"]
    assert selected["origin"]["classification"] == "composta_completa"
    helper, = [row for row in registered if row["synthetic"]]
    return {"explicit": 32, "composite": selected, "synthetic": helper, "agrees_with_08": True}


def evaluate(cases, folder, old):
    by_key = {(case["unit"], case["profile"]): case for case in cases}
    assert all(all(all(comparison.values()) for comparison in case["parity"].values())
               and all(case["B_equals_C"].values()) for case in cases)
    assert all(case["valid"] == (case["unit"] != "invalid.prg") for case in cases), [
        (case["unit"], case["valid"], case["runs"]["A"]) for case in cases
        if case["valid"] != (case["unit"] != "invalid.prg")]
    original = by_key["slots.prg", "original"]
    renamed = by_key["slots.prg", "renomeado"]
    expected = [(owner, *items) for owner, items in SLOTS.items()]
    measured = [grade(case, expected) for case in (original, renamed)]
    for scores in measured:
        assert scores["declaration_counts"] == {"acerto": 2}, scores
        assert all(counts == {"acerto": 5} for counts in scores["counts"].values()), scores
        assert not scores["extra_use_sequences"]
    assert original["runs"]["A"]["channels"]["c"] == renamed["runs"]["A"]["channels"]["c"]
    assert original["volume"]["events"]["resolve"] == 4
    write, read = original["uses"][:2]
    assert write["sequence"] != read["sequence"]
    assert write["fused_evidence"] == read["fused_evidence"] and len(write["fused_evidence"]) == 1
    first, second = [row["id"] for row in measured[0]["declarations"]]
    assert {row["slot"] for row in original["declarations"]} == {1}
    assert {row["origin"]["lexer_name"] for row in original["declarations"]} == {"X"}
    assert [row["origin"]["lexer_name"] for row in renamed["declarations"]] == ["Y", "X"]
    swapped = deepcopy(original)
    for use in swapped["uses"]:
        use["declaration"] = {first: second, second: first}[use["declaration"]]
    negative = grade(swapped, expected)["counts"]["binding"]
    assert negative == {"erro": 5}, negative
    assert [row for row in original["uses"] if row["declaration"] == second] == [
        {**row, "origin": {**row["origin"], "fragments": [
            {**part, "origin": {**part["origin"], "sha256": original["files"]["slots.prg"]["sha256"]}}
            for part in row["origin"]["fragments"]]}} for row in renamed["uses"] if row["declaration"] == second]

    double = by_key["double.prg", "original"]
    digest = double["files"]["double.prg"]["sha256"]
    data = {"cases": cases}
    def lookup(case, mode, *values):
        return query(data, case["unit"], case["profile"], mode, *values)

    mult = lookup(double, "inverse", "double.prg", digest, 87, 88)["matches"]
    assert len(mult) == 2 and len({row["record"]["sequence"] for row in mult}) == 2
    target, = double["declarations"]
    assert coordinates(target, "double.prg") == ((66, 67),)
    assert all(row["record"]["declaration"] == target["id"] and row["record"]["access"] == "R" for row in mult)
    unbound, = [row for row in double["uses"] if coordinates(row, "double.prg") == ((119, 120),)]
    assert unbound["declaration"] is None and unbound["events"][0]["scope"] == 0
    assert b"Warning" in double["runs"]["A"]["diagnostic"].encode()
    joined = by_key["joined.prg", "original"]
    function, = lookup(joined, "functions")["functions"]
    assert function["registered_name"] == "JOINEDDEMO"
    assert coordinates(function, "joined.prg") == ((35, 41), (43, 47))
    assert joined["join_count"] == 3
    target, = joined["declarations"]
    assert coordinates(target, "joined.prg") == ((51, 53),)
    assert [coordinates(row, "joined.prg") for row in joined["uses"]] == [
        ((74, 75), (77, 78)), ((88, 89), (91, 92))]
    assert all(row["declaration"] == target["id"] and row["access"] == "R" for row in joined["uses"])
    partial = by_key["partial.prg", "original"]
    use, = partial["uses"]
    target, = partial["declarations"]
    assert use["declaration"] == target["id"] and use["access"] == "R"
    assert use["origin"]["classification"] == "parcial"
    fragment, gap = use["origin"]["fragments"]
    assert fragment["value"] == "A" and fragment["origin"]
    assert gap["value"] == "Tail" and gap["origin"] is None
    invalid = by_key["invalid.prg", "original"]
    corrupted = deepcopy(double)
    corrupted["uses"].pop()
    controls = {
        "invalid": lookup(invalid, "use", 1)["reason"],
        "wrong_revision": lookup(double, "inverse", "double.prg", "0" * 64, 87, 88)["reason"],
        "missing_profile": query(data, double["unit"], "ausente", "functions")["reason"],
        "removed_event": query({"cases": [corrupted]}, double["unit"], double["profile"], "functions")["reason"],
        "partial_coverage": lookup(double, "inverse", "double.prg", digest, 0, 1)["reason"],
    }
    assert controls == {"invalid": "unidade_invalida_ou_sem_paridade", "wrong_revision": "revisao_errada",
                        "missing_profile": "perfil_ausente", "removed_event": "dados_incompletos_ou_evento_removido",
                        "partial_coverage": "cobertura_incompleta_sem_correspondencia"}
    alert = by_key["src/rtl/alert.prg", "original"]
    return {"slots": measured, "swapped_ids_rejected": negative, "runtime": run_fixture(folder, old),
            "duplicates": [row["record"]["sequence"] for row in mult], "undeclared": unbound,
            "joined": {"registry": function["id"], "joins": joined["join_count"]},
            "query_controls": controls, "partial": use, "alert": grade(alert, ALERT),
            "tgetlist": regression(by_key[old.REAL, "original"]), "rename_generated_c_identical": True}
