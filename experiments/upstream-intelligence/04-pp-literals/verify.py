"""Exercise the official PP and evaluate its explicit identity events."""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

from query import configurations, inverse

LAB = Path(__file__).resolve().parent
PREVIOUS = LAB.parent / "03-pp-trace"
ROOT, TMP = map(Path, sys.argv[1:3])
module = importlib.util.spec_from_file_location("up03_verify", PREVIOUS / "verify.py")
old = importlib.util.module_from_spec(module)
# Upstream 03 initializes its source paths from argv during import.
arguments = sys.argv
sys.argv = arguments[:3]
try:
    module.loader.exec_module(old)
finally:
    sys.argv = arguments
run, digest = old.run, old.digest
GABARITO = PREVIOUS / "fixtures/gabarito.json"
PUBLISHED = PREVIOUS / "results/observations.json"
PROFILE_LABELS = ("unit-a-single", "unit-b-single", "unit-a-repeat", "unit-b-repeat")
MEMORY = "#xtranslate ORIGIN => Tick()\nQOut( ORIGIN )\n"


def read_json(path):
    return json.loads(path.read_bytes())


def snapshot():
    status, ignored = old.snapshot()
    names = old.git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    tracked_and_local = {}
    for name in set(names.split(b"\0")) - {b""}:
        path = ROOT / os.fsdecode(name)
        if path.is_symlink():
            tracked_and_local[name] = os.readlink(path)
        elif path.is_file():
            tracked_and_local[name] = digest(path.read_bytes())
    return status, ignored, tracked_and_local, old.git("ls-files", "--stage", "-z"), old.git("rev-parse", "HEAD")


def build(modes):
    flags = ["-O2", "-g0", "-Wall", "-Wextra", "-Werror", f"-I{old.INCLUDE}"]
    temporary = TMP / "ppcore.c"
    providers = {}
    for mode in modes:
        source = old.CORE
        defines = []
        if mode != "official":
            if mode == "physical":
                shutil.copyfile(old.CORE, temporary)
                for name in ("copy", "output", "physical"):
                    run(["patch", "--batch", "--fuzz=0", temporary, PREVIOUS / f"{name}.patch"])
            else:
                run(["patch", "--batch", "--fuzz=0", temporary, LAB / "literal.patch"])
            source = temporary
            defines = ["-DUP03_OUTPUT", "-DUP03_PHYSICAL"]
        obj = TMP / f"{mode}.o"
        run(["gcc", "-std=gnu99", *flags, *defines, f"-I{PREVIOUS}", "-c", source, "-o", obj])
        for client, suffix in ((old.OLD / "probe.c", ""), (LAB / "memory_probe.c", "-memory")):
            name = mode + suffix
            link_map = TMP / f"{name}.map"
            link = run(["gcc", "-std=c99", *flags, client, obj, f"-L{old.LIB}", "-lhbpp",
                        "-lhbnortl", "-lhbcommon", "-lm", "-lrt",
                        f"-Wl,-Map,{link_map},--trace-symbol=hb_pp_tokenGet",
                        "-o", TMP / name], tag=f"link-{name}")
            assert f"{obj}: definition of hb_pp_tokenGet".encode() in link.stderr, name
            assert "libhbpp.a(ppcore.o)" not in link_map.read_text(), name
            providers[name] = obj.name
    return providers


class Trace:
    """Keep historical ancestry and reject edges or outputs using dead IDs."""

    def __init__(self, raw, token_count):
        self.parents = {}
        self.physical = {}
        self.outputs = {}
        self.events = Counter()
        self.rewritten = []
        live, seen = set(), set()
        for row in raw.decode().splitlines():
            event, *f = row.split("\t")
            self.events[event] += 1
            if event == "expansion":
                assert int(f[0]) == self.events[event]
            elif event in ("copy", "literal"):
                if event == "copy":
                    exp, _, occurrence, _, source, clone = map(int, f[:6])
                    marker = bytes.fromhex(f[6]).decode()
                    edge = {"expansion": exp, "marker": marker, "occurrence": occurrence}
                else:
                    exp, source, clone = map(int, f)
                    edge = {"expansion": exp}
                assert exp == self.events["expansion"]
                assert source < clone and clone not in seen and (source in live or source not in seen)
                seen.update((source, clone))
                live.update((source, clone))
                self.parents[clone] = {"kind": event, "from": source, "to": clone, **edge}
            elif event == "physical":
                token, file, start, end = f
                token = int(token)
                assert token not in seen
                live.add(token)
                seen.add(token)
                self.physical[token] = (file, int(start), int(end))
            elif event == "output":
                seq, token = map(int, f)
                assert seq == self.events[event] and (token == 0 or token in live)
                self.outputs[seq] = token
            elif event in ("rewrite", "free"):
                token = int(f[0])
                live.remove(token)
                if event == "rewrite":
                    self.rewritten.append(token)
            elif event == "reuse":
                assert int(f[0]) not in seen
            else:
                raise AssertionError(event)
        assert not live and len(self.outputs) == token_count

    def occurrence(self, seq, word, directory):
        token = root = self.outputs[seq]
        chain = []
        while root in self.parents:
            edge = self.parents[root]
            chain.append(edge)
            root = edge["from"]

        kind, reason, origin = "unknown", None, None
        if root in self.physical:
            path, start, end = self.physical[root]
            path = (directory / path).resolve().relative_to(directory)
            data = (directory / path).read_bytes()
            assert 0 <= start < end <= len(data) and data[start:end] == word, (path, start, seq)
            origin = {"path": path.as_posix(), "sha256": digest(data), "range": [start, end]}
            kind = "literal" if any(e["kind"] == "literal" for e in chain) else (
                "argument" if chain else "direct")
        else:
            reason = "raiz_sem_coordenada_fisica" if root else "sem_identidade_no_retorno"

        return {"seq": seq, "value": word.decode(), "class": kind, "origin": origin,
                "reason": reason, "identity": {"output": token, "root": root, "edges": chain[::-1]}}


def coordinates(record):
    origin = record["origin"]
    return [origin["path"], *origin["range"]] if origin else None


def expected(case, region_name):
    if not isinstance(region_name, str) or case.get("physical_unknown"):
        return None, "unknown"
    kind = "literal" if region_name == "literal" else (
        "direct" if not case["markers"] else "argument")
    return list(old.region(case, region_name)[:3]), kind


def grade(wanted, records):
    score = {"correct": 0, "wrong": 0, "unknown": 0, "extra": 0}
    for (interval, kind), record in zip(wanted, records, strict=True):
        actual = coordinates(record)
        if actual is None:
            score["unknown"] += 1
        elif interval is None:
            score["extra"] += 1
        elif (actual, record["class"]) != (interval, kind):
            score["wrong"] += 1
        else:
            score["correct"] += 1
    return score


def channel_hashes(public):
    return {key: digest(value) for key, value in public.items() if key != "status"}


def cover(public, unit, directory):
    paths = {unit}
    for line in public["tsv"].splitlines():
        if line.startswith(b"include\t"):
            paths.add(os.fsdecode(bytes.fromhex(line.split(b"\t")[1].decode())))
    files = {}
    for path in sorted(paths):
        actual = (directory / path).resolve()
        if actual.is_file():
            files[actual.relative_to(directory).as_posix()] = digest(actual.read_bytes())
    return files


def study(label, case, modes, *, memory=False, diagnostic=False):
    directory = TMP / label
    fixture_case = {**case, "regions": {}} if label == "twice" else case
    files = {} if memory else old.fixture_files(fixture_case)
    if label == "twice":
        files.update({path.name: path.read_bytes() for path in (LAB / "fixtures").iterdir()})
        for key in case["regions"]:
            file, start, end, word = old.region(case, key)
            assert files[file][start:end] == word.encode()
    old.materialize(directory, files)
    suffix = "-memory" if memory else ""
    public, _ = old.probe("official" + suffix, directory, case)
    assert public["status"] == int(diagnostic), label
    if diagnostic:
        assert b"up03-absent.ch" in public["tsv"] + public["diagnostics"]
    rows = old.tokens(public["tsv"])
    targets = old.calls(rows)  # Evaluate the frozen sentinels only after native processing.
    assert "".join(value for _, value in targets) == case["base"], label
    result = {"unit": "<buffer>" if memory else case["unit"], "profile": case.get("defines", []),
              "files_read": {} if memory else cover(public, case["unit"], directory),
              "public_sha256": channel_hashes(public), "status": public["status"], "modes": {}}
    if diagnostic:
        result["include_diagnostic"] = [line.decode() for line in public["tsv"].splitlines()
                                        if b"up03-absent.ch" in line]
    for mode in modes[1:]:
        observed, raw = old.probe(mode + suffix, directory, case)
        assert observed == public, (label, mode, [key for key in public if public[key] != observed[key]])
        trace = Trace(raw, len(rows))
        by_sequence = {seq: word for seq, _, word in rows}
        records = [trace.occurrence(seq, by_sequence[seq], directory) for seq, _ in targets]
        result["modes"][mode] = {
            "occurrences": records, "events": dict(trace.events), "event_bytes": len(raw),
            "event_sha256": digest(raw), "rewritten_ids": trace.rewritten,
        }
    return result, files, directory, public


def mutation(directory, case, want):
    public, _ = old.probe("official", directory, case)
    assert public["status"] == 0, directory.name
    got = "".join(value for _, value in old.calls(old.tokens(public["tsv"])))
    assert got == want, (directory.name, case["unit"], want, got)
    evidence = old.compiler(directory, case, public, want)
    # Every profile must build independently even when sharing one edited CH.
    shutil.rmtree(directory / "work")
    (directory / "observe").unlink()
    return {"expected": want, "pp": got, "c": old.emitted_calls(evidence["c"]),
            "execution": evidence["execution"].split()[-1].decode(),
            "c_sha256": digest(evidence["c"]), "execution_sha256": digest(evidence["execution"]),
            "ppo_sha256": digest(evidence["ppo"]), "ppt_sha256": digest(evidence["ppt"])}


def separate_mutations(label, case, files, published):
    results = {}
    for key in case["regions"]:
        filename, start, end, word = old.region(case, key)
        previous = published[key]
        assert previous["interval"] == [filename, start, end]
        directory = TMP / f"edit-{label}-{key}"
        replacement = previous["replacement"]
        old.materialize(directory, old.edit(files, filename, start, word, replacement))
        results[key] = {**mutation(directory, case, previous["expected"]),
                        "interval": previous["interval"], "replacement": replacement}
    return results


def profile_mutations(cases, fixtures, published):
    files = fixtures[PROFILE_LABELS[0]]
    assert all(fixtures[label] == files for label in PROFILE_LABELS)
    edits = [
        ("profile-single", "profile.ch", 138, "RightHit", "LeftHit", ("TL", "TL", "TTL", "TTL")),
        ("profile-repeat", "profile.ch", 73, "LeftHit", "RightHit", ("TR", "TR", "TTR", "TTR")),
        ("argument-a", "unit_a.prg", 77, "Tick", "LeftHit", ("LR", "TR", "LLL", "TTL")),
        ("argument-b", "unit_b.prg", 77, "Tick", "LeftHit", ("TR", "LR", "TTL", "LLL")),
    ]
    output = {}
    for name, path, start, old_word, new_word, wants in edits:
        directory = TMP / f"edit-{name}"
        old.materialize(directory, old.edit(files, path, start, old_word, new_word))
        edit = {"interval": [path, start, start + len(old_word)], "replacement": new_word}
        runs = {}
        for label, want in zip(PROFILE_LABELS, wants, strict=True):
            prior = next(value for value in published[label]["C"].values()
                         if value["interval"] == edit["interval"])
            assert (want, new_word) == (prior["expected"], prior["replacement"]), (name, label)
            runs[label] = mutation(directory, cases[label], want)
        output[name] = {**edit, "cases": runs}
    return output


def evaluate(reference_only):
    modes = ("official", "physical") if reference_only else ("official", "physical", "literal")
    provenance = old.tool_metadata()
    assert provenance["harbour_build"] and provenance["hbmk2_version"]
    provenance["link_ppcore"] = build(modes)
    provenance["python"] = sys.version.split()[0]
    provenance["reference_sha256"] = digest(PUBLISHED.read_bytes())
    provenance["gabarito_sha256"] = digest(GABARITO.read_bytes())
    provenance["patch_sha256"] = {
        name: digest((folder / name).read_bytes()) for folder, name in
        [(PREVIOUS, name) for name in ("copy.patch", "output.patch", "physical.patch")]
        + [(LAB, "literal.patch")]
    }
    cases = read_json(GABARITO)
    published = read_json(PUBLISHED)["cases"]
    assert cases.keys() == published.keys() and len(cases) == 14
    results, fixtures, regression = {}, {}, {}
    totals = {mode: Counter() for mode in modes[1:]}
    for label, case in cases.items():
        result, files, directory, public = study(label, case, modes)
        reference = published[label]["B"]["physical"]
        measured = result["modes"]["physical"]["occurrences"]
        prior_targets = reference["physical"]
        assert [coordinates(row) for row in measured] == prior_targets, (label, "referência")
        assert [row["identity"]["root"] for row in measured] == reference["origin_ids"], label
        expected_rows = [expected(case, key) for key in case["origins"]]
        result["expected"] = expected_rows
        result["reference"] = prior_targets
        for mode in modes[1:]:
            records = result["modes"][mode]["occurrences"]
            score = grade(expected_rows, records)
            totals[mode].update(score)
            result["modes"][mode]["score"] = score
            if mode == "literal":
                assert all(coordinates(row) == previous
                           for row, previous in zip(records, prior_targets, strict=True) if previous), label
        results[label] = result
        fixtures[label] = files
        if not reference_only:
            official = old.compiler(directory, case, public, case["base"])
            result["compiler_sha256"] = channel_hashes(official)
            result["compiler_sequence"] = old.emitted_calls(official["c"])
            current = {**result["public_sha256"], **result["compiler_sha256"]}
            result["hash_differences_from_up03"] = sorted(
                key for key, value in published[label]["public_and_compiler_sha256"].items()
                if current.get(key) != value)
    assert totals["physical"] == {"correct": 25, "unknown": 9, "wrong": 0, "extra": 0}
    if reference_only:
        return {"cases": 14, "score": totals["physical"]}

    assert totals["literal"] == {"correct": 31, "unknown": 3, "wrong": 0, "extra": 0}, totals
    survivor = results["survivor"]
    original = survivor["modes"]["literal"]["occurrences"]
    assert [row["value"] for row in original] == ["Tick", "Tick"]
    swapped = [{**row, "origin": other["origin"], "class": other["class"]}
               for row, other in zip(original, reversed(original), strict=True)]
    swapped_score = grade(survivor["expected"], swapped)
    assert swapped_score == {"wrong": 2, "unknown": 0, "extra": 0, "correct": 0}
    assert len(results["nested"]["modes"]["literal"]["rewritten_ids"]) == 1
    assert sum(case["modes"]["literal"]["events"].get("reuse", 0)
               for case in results.values()) > 0

    for label, case in cases.items():
        if label not in PROFILE_LABELS:
            regression[label] = separate_mutations(label, case, fixtures[label], published[label]["C"])
    shared = profile_mutations(cases, fixtures, published)
    regression_count = sum(map(len, regression.values())) + sum(len(edit["cases"]) for edit in shared.values())
    assert regression_count == 41

    twice = {"unit": "twice.prg", "base": "TTTT", "regions": {
        "first": [75, "Tick"], "second": [91, "Tick"], "literal": [39, "Tick", "twice.ch"]},
        "origins": ["first", "literal", "second", "literal"], "markers": [["arg"], ["arg"]]}
    extra, files, directory, public = study("twice", twice, modes)
    extra["expected"] = [expected(twice, key) for key in twice["origins"]]
    assert grade(extra["expected"], extra["modes"]["literal"]["occurrences"])["correct"] == 4
    old.compiler(directory, twice, public, "TTTT")
    twice_edits = {key: {"interval": list(old.region(twice, key)[:3]),
                        "replacement": "LeftHit", "expected": want}
                   for key, want in zip(twice["regions"], ("LTTT", "TTLT", "TLTL"), strict=True)}
    extra["mutations"] = separate_mutations("twice", twice, files, twice_edits)

    memory, *_ = study("memory", {"unit": MEMORY, "regions": {}, "base": "T"}, modes, memory=True)
    observed, = memory["modes"]["literal"]["occurrences"]
    assert observed["reason"] == "raiz_sem_coordenada_fisica"
    assert [edge["kind"] for edge in observed["identity"]["edges"]] == ["literal"]

    diagnostic, *_ = study("diagnostic", {"unit": "bad.prg", "regions": {}, "base": ""},
                           modes, diagnostic=True)
    report = {
        "provenance": provenance,
        "matrix": results, "matrix_score": totals, "negative_survivor": swapped_score,
        "regression_count": regression_count, "regression": regression, "shared_edits": shared,
        "twice": extra, "memory": memory, "diagnostic": diagnostic,
    }
    profile_cases = configurations(report)
    revision = results["unit-a-single"]["files_read"]["profile.ch"]
    inverse_evidence = {}
    for name, path, sha, start, end, counts in (
        ("single", "profile.ch", revision, 138, 146, (1, 1, 0, 0)),
        ("repeat", "profile.ch", revision, 73, 80, (0, 0, 1, 1)),
        ("argument_a", "unit_a.prg", results["unit-a-single"]["files_read"]["unit_a.prg"],
         77, 81, (1, 0, 2, 0)),
    ):
        found = inverse(profile_cases, path, sha, start, end)
        assert tuple(found["covered"].get(label, {"count": 0})["count"]
                     for label in PROFILE_LABELS) == counts, found
        if path.endswith(".ch"):
            assert set(found["covered"]) == set(PROFILE_LABELS), found
        inverse_evidence[name] = found
    origin = extra["modes"]["literal"]["occurrences"][1]["origin"]
    found = inverse(profile_cases, origin["path"], origin["sha256"], *origin["range"])
    assert found["covered"]["twice"]["count"] == 2, found
    inverse_evidence["twice"] = found
    report["inverse"] = inverse_evidence
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", action="store_true", help="validar só a referência de 03")
    args = parser.parse_args(arguments[3:])
    before = snapshot()
    try:
        report = evaluate(args.reference)
    finally:
        assert snapshot() == before, "Mudança no checkout, no índice ou nos produtos ignorados"
    report["ignored_files_verified"] = len(before[1])
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
