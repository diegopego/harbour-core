"""Check structured answers privately and report the criteria for manual review."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import random

from make_packages import ECONOMIC, HERE, SEED


def load(path):
    return json.loads(path.read_text())


def expected_ids(arm, mode, tasks):
    order = list(range(1, 7))
    random.Random(SEED).shuffle(order)
    side = {pair: index % 2 ^ (arm == "B") for index, pair in enumerate(order)}
    return {key for key, task in tasks.items() if task["side"] == side[task["pair"]]
            and (mode == "full" or task["pair"] in ECONOMIC)}


def compare(expected, actual):
    if not isinstance(actual, dict):
        return list(expected)
    return [field for field, value in expected.items()
            if type(actual.get(field)) is not type(value) or actual[field] != value]


def assess(answers, gold, task_ids):
    result = {}
    for key in sorted(task_ids):
        row = answers.get(key)
        if not isinstance(row, dict):
            result[key] = {"status": "missing"}
            continue
        facts = gold[key]["facts"]
        missed = compare(facts, row.get("facts"))
        manual = [field for field in ("conclusion", "evidence", "limits", "metrics") if field not in row]
        result[key] = dict(status="review", facts_correct=len(facts) - len(missed),
                           facts_total=len(facts), wrong_fields=missed, missing_sections=manual)
    return dict(tasks=result, unexpected_ids=sorted(set(answers) - task_ids))


def controls(gold, tasks):
    truth = {key: {"facts": item["facts"]} for key, item in gold.items()}
    for mode in ("economic", "full"):
        ids_a = expected_ids("A", mode, tasks)
        ids_b = expected_ids("B", mode, tasks)
        assert not ids_a & ids_b and len(ids_a) == len(ids_b) == (2 if mode == "economic" else 6)
        for ids in (ids_a, ids_b):
            result = assess({key: truth[key] for key in ids}, gold, ids)
            assert all(not row["wrong_fields"] for row in result["tasks"].values())
            assert not result["unexpected_ids"]
    wrong = deepcopy(truth)
    wrong["lima"]["facts"]["escopos"].reverse()
    wrong["cobre"]["facts"]["destinos"].reverse()
    wrong["mica"]["facts"]["emissao"] = True
    wrong["neve"]["facts"].update(seguro=True, limites=[])
    wrong["duna"]["facts"]["intervalos"] = True  # True == 1 in Python.
    del wrong["cedro"]
    result = assess(wrong, gold, set(gold))
    misses = {key: row.get("wrong_fields") for key, row in result["tasks"].items()}
    assert misses == dict(ambar=[], cedro=None, cobre=["destinos"], coral=[], duna=["intervalos"],
                          jade=[], lima=["escopos"], mica=["emissao"], nacre=[],
                          neve=["seguro", "limites"], onix=[], seda=[])
    return misses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=("A", "B"))
    parser.add_argument("--mode", choices=("economic", "full"), default="economic")
    parser.add_argument("--answers", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    gold, tasks = (load(HERE / path) for path in ("GABARITO.json", "tasks.json"))
    if args.self_test:
        result = controls(gold, tasks)
    elif args.arm and args.answers:
        result = assess(load(args.answers), gold, expected_ids(args.arm, args.mode, tasks))
    else:
        parser.error("use --self-test ou informe --arm e --answers")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
