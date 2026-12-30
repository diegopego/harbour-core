"""Read-only direct-profile preview. No language decisions outside Harbour."""
from bisect import bisect_left
from contextlib import closing
from difflib import unified_diff
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter
from uuid import uuid4

import declared_type
import project
import workspace
from authority import spelling
from build import LAB, OBSERVER_ABI, sha
from live import command, digest, milliseconds
from transport import decode, require


def projection(data):
    return digest([data["proof"]["binding"], data["evidence"]["expression_origins"]])


def compile_pair(folder, label, recipe, reference, body, overlay):
    """Run independent official and observed binaries with identical input mounts."""
    started = perf_counter()
    unit = recipe["unit"]
    mounts = ["/usr/bin/bwrap", "--ro-bind", "/", "/"]
    if overlay:
        source = folder / (label + ".prg")
        source.write_bytes(body)
        mounts.extend(["--ro-bind", str(source), unit])
    run = uuid4().hex
    events = folder / (label + ".tsv")
    results = []
    for binary, observe in ((reference, False), (recipe["compiler"], True)):
        products = folder / (label + ("-on" if observe else "-official"))
        products.mkdir()
        env = dict(recipe["environment"], TMPDIR=str(products))
        if observe:
            env.update(UP18B_RUN=run, UP18B_EVENTS=str(events), HBCI_PREVIEW="1")
        require(sha(Path(binary["path"]).read_bytes()) == binary["sha256"], "binário alterado")
        argv = command(recipe, binary["path"], products)
        proc = subprocess.run([*mounts, "--bind", str(folder), str(folder), "--", *argv],
                              cwd=recipe["cwd"], env=env, capture_output=True, timeout=60)
        if proc.returncode:
            diagnostics = proc.stderr.decode(errors="replace")
            primary = next((line for line in diagnostics.splitlines() if " Error " in line), "")
            require(False, f"{label} recusado pelo compilador: {primary}\n{diagnostics}")
        outputs = {p.name: sha(p.read_bytes()) for p in products.iterdir()}
        require(outputs, "compilação sem produtos")
        results.append(dict(products=outputs, diagnostics=[
            sha(value.replace(os.fsencode(products), b"$OUTPUT")) for value in (proc.stdout, proc.stderr)]))
    require(results[0] == results[1], label + " diverge da referência oficial")
    payload = events.read_bytes()
    data = decode(payload, run, recipe, 0, preview=True)
    revisions = {d["path"]: d["sha256"] for d in data["dependencies"]}
    require(revisions.get(unit) == sha(body), label + " sem prova dos bytes compilados")
    return data, dict(projection=projection(data), stage=label, run=run, input=sha(body), stream=sha(payload),
                      ms=milliseconds(started), **results[0])


def preprocessing(proof, evidence, sites, unit, changed, tokens):
    """Resolve local handles within one run. Compare only physical facts and order."""
    rules, timeline, firings = {}, [], []
    occupied = set(tokens.values())

    def fixed(origin):
        if not origin:
            return None
        file, start, end, raw = sites[origin]
        node = proof["origins"][origin]
        if file == unit:
            a, b = node["interval"]
            require(all(b <= left or a >= right for left, right in changed),
                    "expansão do PP sobre intervalo editado")
        return [file, start, end, raw.hex()]

    for event in evidence["rule_timeline"]:
        action, key = event["action"], event["rule"]
        site = fixed(event["origin"])
        if action in ("install", "preexisting"):
            rules[key] = (event["category"], event["name"], site)
        rule = rules[key]
        if action == "expand":
            literal, value = proof["outputs"][event["expansion"]]
            output = fixed(literal)
            require(site and site[0] == unit and rule[2] and output and
                    output[0] == rule[2][0] and output[3] == value.hex(),
                    "expansão do PP sem relação física fechada")
            trigger = sites[event["origin"]]
            require(trigger not in occupied, "gatilho do PP compartilhado")
            occupied.add(trigger)
            firing = dict(rule=rule, input=site, literal=output, result=value.hex(),
                          exact=event["exact"], line=event["compiler_line"])
            firings.append(firing)
            timeline.append(firing)
        else:
            timeline.append((action, rule, site))
    require(len(firings) == len(proof["outputs"]), "expansão do PP sem disparo")

    paths, openings = {}, []
    for item in evidence["openings"]:
        if "entry" in item:
            paths[item["entry"]] = len(openings)
        openings.append((item["kind"], item["file"], item.get("errno"),
                         paths[item["parent"]] if item["parent"] else None, item["line"]))
    return dict(expansions=firings, rules=timeline, openings=openings, config=proof["pp"])


def relation(data, unit, edits=(), replacement=b""):
    """Project native edges onto physical coordinates, optionally shifted by a patch."""
    proof, evidence = data["proof"], data["evidence"]
    require(not data["captures"], "captura de variável em bloco")
    require(not evidence["dynamic_variables"], "resolução dinâmica fora do recorte")
    require(not evidence["incomplete_origins"], "origem física incompleta")
    if evidence["gaps"]:
        first = min(data["gaps"], key=lambda gap: gap["start"], default=None)
        detail = f" em {first['line']}:{first['column']} ({first['reason']})" if first else ""
        require(False, "lacunas nativas: " + str(evidence["gaps"]) + detail)
    starts, shifts = [], [0]
    for start, end in edits:
        starts.append(start)
        shifts.append(shifts[-1] + len(replacement) - (end - start))
    changed = set(edits)

    def move(offset):
        return offset + shifts[bisect_left(starts, offset)]

    def point(row):
        require(row and row["file"] == unit, "ocorrência fora do PRG direto")
        return move(row["start"]), move(row["end"])

    def physical(file, start, raw):
        end = start + len(raw)
        if file != unit:
            return file, start, end, raw
        return file, move(start), move(end), replacement if (start, end) in changed else raw

    leaves = {key: physical(node["file"], node["interval"][0], bytes.fromhex(node["bytes"]))
              for key, node in proof["origins"].items()}
    tokens = {}
    for key, (file_id, offset, raw, emitted, origin) in proof["tokens"].items():
        require(file_id and origin and proof["files"][file_id] == unit, "token indireto ou externo")
        site = physical(unit, offset, raw)
        require(len(raw) == len(emitted) and spelling(raw) == spelling(emitted),
                "token truncado ou divergente")
        tokens[key] = site
    obligations = [tokens[key][1:3] for key, in proof["obligation"]]
    require(len(set(obligations)) == len(obligations), "origem compartilhada")
    require(len(set(tokens.values())) == len(tokens), "token físico compartilhado")
    owners, declarations, occurrences = {}, {}, {}
    for scope in data["scopes"]:
        if scope["category"] == "MODULE":
            owners[scope["identity"]] = ("MODULE", unit, scope["name"])
            continue
        require(scope["category"] in ("FUNCTION", "PROCEDURE"), "quadro fora do recorte")
        pos = point(scope["position"])
        owners[scope["identity"]] = pos
        occurrences[pos] = ("routine", scope["category"], scope["name"], scope["visibility"])
    for site, frame in proof["callee"]:
        require(site in tokens and frame in owners, "chamada sem token ou dono")
        pos = tokens[site][1:3]
        require(pos not in occurrences, "nome de chamada compartilhado")
        occurrences[pos] = ("callee", owners[frame], tokens[site][3].hex())
    expressions = evidence["expression_origins"]

    def expr_site(key):
        return tokens[expressions[key]["token"]][1:3]

    transitions = []
    for key, row in expressions.items():
        pos = expr_site(key)
        owner = owners[row["owner_id"]]
        if key in proof["closed"]:
            if proof["closed"][key] == "message":
                require(pos not in occurrences, "seletor compartilhado")
                occurrences[pos] = ("message", owner, row["expanded"])
            else:
                require(occurrences.get(pos) == ("callee", owner, tokens[row["token"]][3].hex()),
                        "redução sem testemunho do parser")
        states = [(s["phase"], s["type"], s["literal"], expr_site(s["peer"]) if s["peer"] else None)
                  for s in row["steps"]]
        selection = [(owners[s["owner"]], s["name"], s["role"]) for s in row["selections"]]
        transitions.append((pos, owner, row["decision"], states, selection))
    for key, decl in data["declarations"].items():
        pos = point(decl)
        fact = evidence["declared_types"].get(key)
        if decl["category"] == "MODULE_STATIC":
            require(owners[decl["owner_id"]][0] == "MODULE" and not decl["initialization"],
                    "STATIC de módulo sem prova direta")
        require(fact and fact["state"] in ("explicit", "absent"), "tipo sem atestado")
        require(pos not in occurrences and decl["owner_id"] in owners, "declaração ambígua")
        declarations[key] = pos
        occurrences[pos] = ("declaration", owners[decl["owner_id"]], decl["category"],
                            fact["state"], fact["token"], fact["parser_code"], fact["class_name"],
                            [point(p["location"]) for p in fact.get("endpoints", [])],
                            decl["initialization"])
    for ref in data["references"]:
        pos = point(ref)
        require(pos not in occurrences and ref["access"] != "U", "uso ambíguo")
        occurrences[pos] = ("reference", owners[ref["owner_id"]], declarations[ref["identity"]],
                            ref["access"], dict(ref["events"]), dict(ref["native_events"]))
    missing = set(obligations) ^ set(occurrences)
    if missing:
        require(False, f"obrigação sem vínculo ou exclusão nativa em {min(missing)}")
    bindings = []
    for expr, target, slot, role, emitted, frame, capture, scope in proof["binding"]:
        owner, site = proof["expressions"][int(expr)]
        require(owner == int(frame) and capture == "0", "captura ou mudança de dono")
        bindings.append((tokens[site][1:3], declarations[int(target)], owners[owner],
                         slot, role, emitted, scope))
    pp = preprocessing(proof, evidence, leaves, unit, changed, tokens)
    return dict(**pp, occurrences=occurrences, bindings=bindings, transitions=transitions, origins=list(leaves.values()),
                tokens=list(tokens.values()),
                lexer=[(code, tokens[site] if site else None) for code, site, _, _ in proof["lexeme"]])


def compare(expected, actual):
    for field, wanted in expected.items():
        observed = actual[field]
        if observed != wanted:
            reason = "divergência na recompilação: " + field
            if field == "expansions":
                reason += " (expansão do PP alterada)"
            if field == "occurrences":
                pos = next(p for p in sorted(wanted.keys() | observed.keys())
                           if wanted.get(p) != observed.get(p))
                reason += f" {pos}, esperado {wanted.get(pos)}, observado {observed.get(pos)}"
            require(False, reason)


def proposal(body, intervals, new):
    cursor, chunks, changes = 0, [], []
    for start, end in intervals:
        require(cursor <= start < end <= len(body), "intervalos sobrepostos ou inválidos")
        raw = body[start:end]
        changes.append(dict(start=start, end=end, before=raw.decode(), sha256=sha(raw),
                            after=new.decode()))
        chunks.extend([body[cursor:start], new])
        cursor = end
    candidate = b"".join([*chunks, body[cursor:]])
    require(candidate != body, "sem mudança")
    return candidate, changes


def query(db, area, root, config, namespace, picked, args, native_id, answer, context):
    started = perf_counter()
    require(answer["state"] == "current" and not answer["diagnostics_observed"]
            and answer["summary"]["accepted"] == 1 and not config["make"] and "hbmk" not in config,
            "requer perfil direto corrente de um único PRG")
    selected = declared_type.query(db, root, namespace, picked, args, native_id, answer)
    require(selected["resolution"] in ("explicit", "absent"), "declaração ausente, ambígua ou sem tipo atestado")
    row, = selected["rows"]
    require(row["transport"] == OBSERVER_ABI, "reindexação necessária")
    generation, unit = row["generation"], row["unit"]
    indexed_key = int(row["id"].split(":")[-1])
    source = Path(unit)
    require(source.resolve() == source, "caminho indireto")
    new = args.to.encode()
    require(new and all(33 <= b <= 126 for b in new), "transporte requer ASCII gráfico sem espaços")
    body = source.read_bytes()
    require(body.endswith(b"\n") and b"\0" not in body, "requer texto com LF final")
    original = body.decode("utf-8")
    manifest = json.loads((LAB / "build/build.json").read_text())
    reference = manifest["binaries"]["reference"]
    deps = dict(db.execute("SELECT file,revision FROM dependency WHERE generation=?", (generation,)))
    require(deps.get(unit) == sha(body), "pré-imagem obsoleta")
    recipe = json.loads(db.execute("SELECT recipe FROM generation WHERE id=?", (generation,)).fetchone()[0])

    def check():
        require((LAB.parent / "current").resolve() == LAB, "instalação substituída")
        active = workspace.choose(workspace.read(area, root), answer["profile"])[1]
        current, available = workspace.discover(root, config)
        require(active == config and current == context["discovery"] and
                workspace.release()["release"] == context["compiler_release"], "perfil ou descoberta alterada")
        configs, failures, _ = workspace.recipes(folder, root, config, current, available)
        require(not failures and configs.get(unit) == recipe and digest(recipe) == row["recipe"],
                "receita divergente")
        require(project.generation_state(db, generation)[0] == "atual" and
                all(sha(Path(path).read_bytes()) == rev for path, rev in deps.items()),
                "PRG ou dependência alterada")
        require(sha(Path(reference["path"]).read_bytes()) == reference["sha256"], "referência alterada")
        with closing(project.open_project(area)) as now:
            require(project.snapshot_of(now, str(root), answer["profile"], None) == answer["snapshot"],
                    "snapshot substituído")

    runs = []

    def collect(stage, content):
        check()
        data, receipt = compile_pair(folder, stage, recipe, reference, content, stage != "baseline")
        require(receipt["stage"] == stage and receipt["input"] == sha(content)
                and all(other["run"] != receipt["run"] for other in runs),
                "recompilação independente ausente: " + stage)
        require({d["path"]: d["sha256"] for d in data["dependencies"]} == {**deps, unit: sha(content)},
                "dependências divergentes")
        require(receipt["projection"] == projection(data), "trilha ou vínculos divergentes após validação")
        runs.append(receipt)
        return data

    with tempfile.TemporaryDirectory(dir="/tmp", prefix="hbci-preview-") as tmp:
        folder = Path(tmp)
        base = collect("baseline", body)
        graph = relation(base, unit)
        matches = [(i, entry) for i, entry in base["declarations"].items()
                   if [entry["start"], entry["end"]] == row["site"][3:]]
        require(len(matches) == 1, "declaração sem correspondência física")
        key, decl = matches[0]

        def type_signature(fact):
            return {**fact, "endpoints": [(p["location"], p["expanded"]) for p in fact.get("endpoints", [])]}

        indexed_owner = db.execute(
            "SELECT s.start,s.end FROM declaration d JOIN scope s ON "
            "s.generation=d.generation AND s.identity=d.owner_id WHERE d.generation=? AND d.identity=?",
            (generation, indexed_key)).fetchone()
        require(tuple(indexed_owner) == graph["occurrences"][tuple(row["site"][3:])][1],
                "dono indexado divergente")
        require([decl[k] for k in ("file", "line", "column", "start", "end")] == row["site"]
                and decl["owner"] == row["owner"] and decl["name"] == row["name"]
                and decl["category"] == row["kind"] and
                type_signature(base["evidence"]["declared_types"][key]) == type_signature(row["declaration"]),
                "declaração indexada divergente")
        neutral = collect("neutral", body)
        compare(graph, relation(neutral, unit))
        require(all(runs[0][k] == runs[1][k] for k in ("diagnostics", "products")),
                "recompilação neutra divergente")
        refs = [r for r in base["references"] if r["identity"] == key]
        indexed_refs = list(db.execute("SELECT start,end,access FROM reference WHERE generation=? "
                                       "AND identity=? ORDER BY start", (generation, indexed_key)))
        require(list(map(tuple, indexed_refs)) == sorted((r["start"], r["end"], r["access"]) for r in refs),
                "usos indexados divergem da observação")
        intervals = sorted((r["start"], r["end"]) for r in [decl, *refs])
        candidate, changes = proposal(body, intervals, new)
        actual = collect("candidate", candidate)
        projected = relation(base, unit, intervals, new)
        candidate_graph = relation(actual, unit)
        compare(projected, candidate_graph)
        shift = 0
        for change in changes:
            begin = change["start"] + shift
            end = begin + len(new)
            require((begin, end) in candidate_graph["occurrences"] and
                    candidate_graph["tokens"].count((unit, begin, end, new)) == 1,
                    "destino sem token único e exato")
            change["candidate"] = [begin, end]
            shift = end - change["end"]
        require([r["stage"] for r in runs] == ["baseline", "neutral", "candidate"],
                "recompilação candidata ausente")
        path = str(source.relative_to(root))

        def lines(text):
            return [line + "\n" for line in text.split("\n")[:-1]]

        diff = "".join(unified_diff(lines(original), lines(candidate.decode()),
                                    "a/" + path, "b/" + path))
        require(diff, "diff vazio")
        check()
    return dict(selected, decision="preview", coverage="direct-unit", changes=changes, diff=diff,
                compiler_reference=reference["sha256"], dependencies=deps, runs=runs,
                transformations=[t for t in graph["transitions"] if t[2] in ("message", "reduced")
                                 or any(s[0] == "check-method" for s in t[3])],
                expansions=graph["expansions"], obligations=len(graph["occurrences"]), evidence=[
                    dict(interval=site, fact=fact) for site, fact in sorted(graph["occurrences"].items())],
                ms=milliseconds(started))
