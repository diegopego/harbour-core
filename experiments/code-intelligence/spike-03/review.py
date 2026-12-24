"""Rescore the published 14-occurrence corpus and verify the reversed PP case."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import measure
import query
from review_legacy import EXPECTED, legacy_mutations, mutate
from test_query import client, find, point

HERE = Path(__file__).resolve().parent
BASE = "82d4aa4bc840a4c655d8a879caae09566385accc"
VARIANTS = ("A_session", "A_project", "B", "C")
KINDS = measure.KINDS
VERDICTS = (
    "binding_correct", "binding_wrong", "candidate_exact", "expected_among_alternatives",
    "candidate_expected_missing", "candidate_empty", "occurrence_absent", "occurrence_extra",
)


def span(raw, file, text, marker=None):
    match = find(raw, text, marker)
    return dict(point(raw, file, text, marker), start=match["start"], end=match["end"])


def source_at(raw, file, start, end):
    return dict(file=file, start=start, end=end, line=raw.count(b"\n", 0, start) + 1,
                byteColumn=start - raw.rfind(b"\n", 0, start))


def oracle(root, expected):
    raw = (root / expected.file).read_bytes()
    first = span(raw, expected.file, expected.needle, expected.marker)
    fragments = []
    if expected.case in ("N3", "N3dead"):
        # Start the search for the second fragment within this exact occurrence.
        start = raw.index(b"er", first["end"])
        second = source_at(raw, expected.file, start, start + 2)
        assert raw[first["start"]:second["end"]] == b"Work, er"
        fragments = [first, second]

    declaration = (root / expected.target).read_bytes()
    regex = rb"(?im)^\s*(STATIC +)?(?:FUNCTION|PROCEDURE) +(" + expected.name.encode() + rb")\s*\("
    match, = re.finditer(regex, declaration)
    assert ("static" if match[1] else "public") == expected.scope
    target = dict(module=expected.target, name=expected.name, scope=expected.scope,
                  source=source_at(declaration, expected.target, *match.span(2)))
    return dict(case=expected.case, module=expected.module, name=expected.name,
                origin=first, fragments=fragments, admissible=[target],
                multiplicity=expected.multiplicity)


def identity(target):
    src = target.get("source") or {}
    return (target.get("module"), target.get("scope"), target.get("name"),
            src.get("file"), src.get("start"), src.get("end"))


def verdict(admissible, row):
    expected = {identity(item) for item in admissible}
    if "target" in row or row["resolution"] == "bound":
        actual = {identity(row["target"])} if row.get("target") else set()
        if row["resolution"] == "bound" and len(expected) == 1 and expected == actual:
            return "binding_correct", "vínculo único com declaração admissível"
        return "binding_wrong", "vínculo declarado sem identidade admissível única"
    actual = {identity(item) for item in row.get("candidates", [])}
    if not actual:
        return "candidate_empty", "nenhuma declaração devolvida"
    if actual == expected:
        return "candidate_exact", "conjunto admissível completo, com resolução hipotética"
    if actual & expected:
        return "expected_among_alternatives", "há alvo admissível e diferença entre os conjuntos"
    return "candidate_expected_missing", "nenhum destino retornado consta do oráculo"


def occurrence_origin(row):
    return [part.get("source") for part in row["fragments"]] if row.get("fragments") else [row["source"]]


def compare(expected, rows):
    checks = []
    anchored = 0
    for row in rows:
        if row["name"] != expected["name"]:
            result, reason = "occurrence_extra", "nome do uso diverge neste intervalo"
        elif occurrence_origin(row) != (expected["fragments"] or [expected["origin"]]):
            result, reason = "occurrence_extra", "intervalo físico ou fragmentos divergentes"
        else:
            anchored += 1
            result, reason = verdict(expected["admissible"], row)
        checks.append(dict(observed=row, verdict=result, reason=reason))
    if anchored != expected["multiplicity"]:
        difference = anchored - expected["multiplicity"]
        checks.append(dict(observed=None, count=abs(difference),
                           verdict="occurrence_extra" if difference > 0 else "occurrence_absent",
                           reason="multiplicidade observada difere da prevista"))
    return checks


def checked_answer(answer, opened, coordinate, expected_origin):
    assert answer["snapshot"] == opened["snapshot"], answer
    assert answer["profile"] == opened["profile"] and answer["valid"] and opened["valid"], answer
    assert answer["coverage"]["modules"] == answer["coverage"]["committed"] == opened["modules"], answer
    assert answer["source"] == expected_origin, (coordinate, expected_origin, answer)
    for row in answer["occurrences"]:
        assert row["occurrence"].split(":", 1)[0] == opened["snapshot"], row
        for target in [*row.get("candidates", []), *([row["target"]] if "target" in row else [])]:
            assert target["snapshot"] == opened["snapshot"], target
    return [row for row in answer["occurrences"] if row["role"] in KINDS]


def normalize_events(rows, version):
    normalized = deepcopy(rows)
    for row in normalized:
        row["occurrence"] = row["occurrence"].replace(version + ":", "S0:")
        for target in [*row.get("candidates", []), *([row["target"]] if "target" in row else [])]:
            assert target.pop("snapshot") == version
    return normalized


def resolve(ask, opened, origin):
    coord = {key: origin[key] for key in ("file", "line", "byteColumn")}
    answer = ask("resolve", snapshot=opened["snapshot"], **coord)
    return checked_answer(answer, opened, coord, origin), answer


def a_session_rows(index, root):
    def position(site):
        file, line, column, size = site
        raw = (root / file).read_bytes()
        start = sum(len(part) for part in raw.splitlines(keepends=True)[:line - 1]) + column
        return source_at(raw, file, start, start + size)

    rows = [row for matches in index.values() for row in matches]
    definitions = {tuple(row["targets"][0]): position(row["site"])
                   for row in rows if row["role"] == "definition" and row["site"] and row["targets"]}
    for name, group in index.items():
        for row in group:
            if row["role"] not in KINDS or not row["site"]:
                continue
            targets = [dict(module=module, scope=scope, name=target_name,
                            source=definitions.get((module, scope, target_name)))
                       for module, scope, target_name in row["targets"]]
            fields = dict(candidates=targets)
            if len(targets) == 1 and row["status"] in ("local", "static", "project"):
                fields = dict(target=targets[0])
            yield dict(module=row["module"], name=name, role=row["role"], source=position(row["site"]),
                       resolution="bound" if "target" in fields else row["status"], emission="native-use",
                       evidence=["IndexSession/routines.prg"], **fields)


def a_project_rows(project, defines):
    for key, members in project.refs.items():
        if len(key) != 2:
            continue
        module, name = key
        definitions = [row["source"] for row in members if row["role"] == "definition" and row["source"]]
        for row in members:
            if row["role"] in KINDS and row["source"]:
                assert row["defines"] == defines, row
                target = dict(module=module, name=name, scope="public" if key in project.public else "static",
                              source=definitions[0] if len(definitions) == 1 else None)
                yield dict(module=row["module"], name=name, role=row["role"], source=row["source"],
                           resolution="candidate", emission="unknown", candidates=[target],
                           evidence=["Project.refs/Routines.lookup"])


def at_site(rows, origin):
    return [row for row in rows if any(
        item and item["file"] == origin["file"] and item["start"] <= origin["start"] < item["end"]
        for item in occurrence_origin(row)
    )]


def differential(work, scratch):
    from index_session import IndexSession
    from project_symbols import Project

    output, profiles = [], []
    totals = {variant: Counter(dict.fromkeys(VERDICTS, 0)) for variant in VARIANTS}
    assert sum(item.multiplicity for item in measure.ORACLE) == 14
    for case, project, profile_name, cases in measure.JOBS:
        key = f"{case}-{profile_name}"
        root = scratch / key
        shutil.copytree(HERE / "cases" / case, root)
        flags = query.PROFILES[profile_name]
        defines = tuple(flag[2:] for flag in flags)
        if flags:
            with (root / project).open("a") as stream:
                stream.write(" ".join(flags) + "\n")
        legacy = IndexSession(work / "tools", root / project, scratch / f"A-{key}")
        profile, _ = legacy.refresh()
        index = Project(work / "syntax", root, profile.modules, (defines,), profile.includes,
                        options=tuple(option for option in profile.options if option not in flags))
        a = dict(A_session=list(a_session_rows(legacy.index, root)), A_project=list(a_project_rows(index, defines)))
        by_position = defaultdict(list)
        for item in cases:
            expected = oracle(root, item)
            origin = expected["origin"]
            by_position[origin["file"], origin["start"], origin["end"]].append(expected)
        batches = [(group, {}) for group in by_position.values()]
        for variant in ("B", "C"):
            with client(work, variant) as (ask, _):
                opened = ask("open", project=f"cases/{case}/{project}", profile=profile_name)
                assert opened["variant"] == variant and opened["profile"] == profile_name
                assert opened["project"] == project and tuple(opened["modules"]) == profile.modules
                assert opened["options"] == list(profile.options), (opened, profile)
                profiles.append(dict(case=case, variant=variant, profile=profile_name,
                                     options=opened["options"], modules=opened["modules"]))
                for group, answers in batches:
                    rows, _ = resolve(ask, opened, group[0]["origin"])
                    answers[variant] = normalize_events(rows, opened["snapshot"])
        for group, answers in batches:
            for variant, rows in a.items():
                answers[variant] = at_site(rows, group[0]["origin"])
            for expected in group:
                entry = dict(profile=profile_name, expected=expected, variants={})
                for variant, rows in answers.items():
                    result = compare(expected, [r for r in rows if r["module"] == expected["module"]])
                    entry["variants"][variant] = result
                    for item in result:
                        totals[variant][item["verdict"]] += item.get("count", 1)
                output.append(entry)
            for variant, rows in answers.items():
                for row in rows:
                    if row["module"] not in {entry["module"] for entry in group}:
                        output.append(dict(profile=profile_name, expected=None, variant=variant, observed=row,
                                           verdict="occurrence_extra", reason="módulo inesperado na origem consultada"))
                        totals[variant]["occurrence_extra"] += 1
    return dict(total_expected=14, totals=totals, profiles=profiles, occurrences=output)


def evaluator_tests(work, history):
    expected = oracle(HERE / "cases/demo", measure.ORACLE[0])
    with client(work) as (ask, _):
        opened = ask("open", project="cases/demo/demo.hbp", profile="default")
        _, answer = resolve(ask, opened, expected["origin"])
    original, = answer["occurrences"]
    assert verdict(expected["admissible"], original)[0] == "candidate_exact"
    for mutation, required in EXPECTED.items():
        actual, = mutate(answer, mutation)["occurrences"]
        verdict_name, reason = verdict(expected["admissible"], actual)
        assert verdict_name == required, (mutation, verdict_name)
        observed = normalize_events([actual], opened["snapshot"])[0]["candidates"]
        history[mutation].update(corrected=verdict_name, reason=reason, observed=observed)
    # A separate control has two predeclared legitimate targets, outside the 14.
    first = expected["admissible"][0]
    legitimate = [first, dict(first, module="second.prg", source=dict(first["source"], file="second.prg"))]
    ambiguous = dict(original, resolution="ambiguous", candidates=list(reversed(legitimate)))
    assert verdict(legitimate, ambiguous)[0] == "candidate_exact"
    assert verdict(legitimate, dict(original, resolution="bound", target=legitimate[0]))[0] == "binding_wrong"
    wrong = dict(original, name="SPARE")
    assert {r["verdict"] for r in compare(expected, [wrong])} == {"occurrence_absent", "occurrence_extra"}
    extra = compare(expected, [original, deepcopy(original)])
    assert any(r["verdict"] == "occurrence_extra" and r.get("count") == 1 for r in extra)
    second = mutate(answer, "module")["occurrences"][0]
    forward, backward = (Counter(r["verdict"] for r in compare(expected, rows))
                         for rows in ([original, second], [second, original]))
    assert forward == backward
    for field, bad in (("profile", "own-worker"), ("snapshot", "different"),
                       ("source", dict(answer["source"], byteColumn=1))):
        try:
            checked_answer(dict(answer, **{field: bad}), opened, expected["origin"], expected["origin"])
        except AssertionError:
            pass
        else:
            raise AssertionError(f"unexpected acceptance for {field}")
    return dict(candidates=history, additional_checks=["legitimate_ambiguity", "wrong_bound",
                "unexpected_use_name", "multiplicity_extra", "row_order", "profile", "snapshot", "origin"])


def native_parity(work, root, modules, profile_name):
    profile = query.hp.discover(root / next(p.name for p in root.glob("*.hbp")))
    flags = (*profile.options, *query.PROFILES[profile_name], "-w3",
             *("-i" + str(p) for p in profile.includes))
    output = {}
    for module in modules:
        b, c = [measure.inspect(work / folder, root, module, flags, f"{root.name}-{module}-{folder}")
                for folder in ("tools", "observed")]
        common = b"".join(line for line in c[0].splitlines(keepends=True)
                          if json.loads(line)["event"] not in {"earlyCall", "callToken"})
        assert b[0] == common and b[1].read_bytes() == c[1].read_bytes() and b[2] == c[2]
        warnings = [line for line in b"".join(b[2]).decode().splitlines() if re.search(r"\b[WEF]\d{4}\b", line)]
        output[module] = dict(hrb_sha256=query.sha(b[1].read_bytes()),
                              common_stream_sha256=query.sha(common), common_events=len(common.splitlines()),
                              diagnostics_equal=True, diagnostic_lines=warnings, flags=list(profile.options) +
                              list(query.PROFILES[profile_name]) + ["-w3", "-q0", "-gh"])
    return output


def order_controls(work, scratch):
    result = {}
    tests = (("new", "new.hbp", "default", ("local.prg", "public.prg"), measure.ORACLE[10:12]),
             ("demo", "demo.hbp", "default", ("app.prg",), measure.ORACLE[:1]),
             ("profile", "variant.hbp", "default", ("variant.prg", "service.prg"), measure.ORACLE[4:5]),
             ("profile", "variant.hbp", "own-worker", ("variant.prg", "service.prg"), measure.ORACLE[5:6]))
    for case, project, profile, modules, expected_cases in tests:
        for order in (("original", "reversed") if case == "new" else ("original",)):
            label = f"{case}-{profile}-{order}"
            root = scratch / label
            shutil.copytree(HERE / "cases" / case, root)
            if order == "reversed":
                path = root / "local.prg"
                lines = path.read_bytes().splitlines(keepends=True)
                fn, = [i for i, line in enumerate(lines) if b"JOINFN" in line]
                call, = [i for i, line in enumerate(lines) if b"JOINCALL" in line]
                assert fn + 1 == call
                lines[fn], lines[call] = lines[call], lines[fn]
                path.write_bytes(b"".join(lines))
            evidence = {}
            for variant in ("B", "C"):
                with client(work, variant) as (ask, _):
                    opened = ask("open", root=str(root), project=project, profile=profile)
                    assert opened["profile"] == profile
                    assert ("-DOWN_WORKER" in opened["options"]) == (profile == "own-worker")
                    occurrences = {}
                    for item in expected_cases:
                        spec = oracle(root, item)
                        from_first, _ = resolve(ask, opened, spec["origin"])
                        if spec["fragments"]:
                            from_second, _ = resolve(ask, opened, spec["fragments"][1])
                            assert from_first == from_second, (from_first, from_second)
                        rows = normalize_events(from_first, opened["snapshot"])
                        check, = compare(spec, rows)
                        should_bind = item.case.startswith("E11") or (item.case == "N3" and variant == "C")
                        assert check["verdict"] == ("binding_correct" if should_bind else "candidate_exact"), check
                        assert check["observed"]["emission"] == ("native-use" if should_bind else "unknown"), check
                        if item.case == "N3" and variant == "C":
                            assert "callToken-same-node" in check["observed"]["evidence"], check
                        occurrences[item.case] = dict(expected=spec, **check)
                    diagnostics = ask("diagnostics", snapshot=opened["snapshot"])
                    evidence[variant] = dict(occurrences=occurrences, hrb=diagnostics["hrb"],
                                             diagnostics=diagnostics["diagnostics"])
            assert evidence["B"]["hrb"] == evidence["C"]["hrb"]
            assert evidence["B"]["diagnostics"] == evidence["C"]["diagnostics"]
            inputs = {module: query.sha((root / module).read_bytes()) for module in modules}
            result[label] = dict(inputs=inputs, variants=evidence,
                                 parity=native_parity(work, root, modules, profile))
    return result


def put(out, name, data):
    (out / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="fresh output of reproduce.sh")
    parser.add_argument("output", type=Path, help="new results directory")
    args = parser.parse_args()
    work = query.configure(args.work)
    args.output.mkdir(parents=True, exist_ok=True)
    baselines = [json.loads(file.read_text()) for file in (HERE / "results/measurements.json", work / "results.json")]
    for key in ("totals", "rows"):
        assert baselines[0]["comparison"][key] == baselines[1]["comparison"][key], key
    mutations = evaluator_tests(work, legacy_mutations(work))
    with TemporaryDirectory(prefix="spike03-review-") as temp:
        scratch = Path(temp)
        result = differential(work, scratch / "benchmark")
        controls = order_controls(work, scratch / "controls")
    put(args.output, "mutations", mutations)
    put(args.output, "candidates", dict(base=BASE, legacy_reproduction=baselines[1]["comparison"]["totals"],
                                        environment=baselines[1]["environment"], **result))
    put(args.output, "order", controls)
    print(json.dumps(result["totals"], ensure_ascii=False, indent=2))
    disallowed = ("binding_wrong", "expected_among_alternatives", "candidate_expected_missing",
                  "candidate_empty", "occurrence_extra")
    assert all(not totals[field] for totals in result["totals"].values() for field in disallowed)
    assert all(not result["totals"][variant]["occurrence_absent"] for variant in ("B", "C"))
    print("Mutações, ordem das expansões, E1/E11 e paridade B/C conferidos")


if __name__ == "__main__":
    main()
