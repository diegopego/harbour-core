"""Replay controlled response mutations through the published evaluator."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import measure
import query
from test_query import fixture, point


MUTATIONS = {
    "module": "other.prg",
    "scope": "static",
    "name": "SPARE",
    "empty": None,
    "extra": None,
}
EXPECTED = {key: "candidate_expected_missing" for key in ("module", "scope", "name")}
EXPECTED.update(empty="candidate_empty", extra="expected_among_alternatives")


def mutate(answer, mutation):
    altered = deepcopy(answer)
    row, = altered["occurrences"]
    target, = row["candidates"]
    if mutation == "empty":
        row["candidates"] = []
    elif mutation == "extra":
        row["candidates"].append(dict(target, module="other.prg"))
    else:
        target[mutation] = MUTATIONS[mutation]
    return altered


def legacy_mutations(work):
    coordinate = point(fixture("demo", "app.prg"), "app.prg", "Worker", "RETURN IIF")
    request = query.Session.request
    records = {}
    for mutation in MUTATIONS:
        observed = []

        def substituted(session, params):
            answer = request(session, params)
            if session.variant == "B" and params["op"] == "resolve" and all(
                params.get(key) == value for key, value in coordinate.items()
            ):
                changed = mutate(answer, mutation)
                observed.append(changed["occurrences"][0]["candidates"])
                return changed
            return answer

        with TemporaryDirectory(prefix="spike03-legacy-") as temp:
            with patch.object(query.Session, "request", substituted):
                result = measure.differential(work, Path(temp))
        original_verdict, = [row["B"] for row in result["rows"] if row["case"] == "E1"]
        assert len(observed) == 1 and original_verdict["candidate"] == 1
        records[mutation] = dict(legacy=original_verdict, observed=observed[0],
                                 expected_verdict=EXPECTED[mutation])
    return records
