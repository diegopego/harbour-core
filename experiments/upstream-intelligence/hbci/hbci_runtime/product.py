"""One actual hbmk2 link, with a separate uninstrumented control."""
from contextlib import closing
import json
from pathlib import Path
import tempfile

from capture import fingerprint, run
import archive
import coordinator
import elf64
import evidence as proof
import expression_origin
import hbmk
from live import canonical, digest, relation_digest
import native
import project
from transport import require
from workspace import contained, discover, release

ORIGIN = "hbmk2_elf_v3"
ARCHIVE_ORIGIN = "hbmk2_archive_v4"


def validate_identity(snapshot, identity, payload, inputs):
    require((payload["origin"], payload["format"]) in ((ORIGIN, 3), (ARCHIVE_ORIGIN, 4))
            and identity == digest([snapshot, "native", None, payload, inputs]),
            "recibo final divergente")


def layout_symbols(obj, folder):
    return dict(enumerate(elf64.read(obj, 1)[0])), {}


def collect(area, root, view, config, requested, names=()):
    cfg = config.get("hbmk", {})
    require(cfg.get("protocol") == 1 and Path(cfg["descriptor"]).parent == root,
            "crie perfil init --native-evidence com HBP na raiz e indexe novamente")
    with closing(project.open_project(area)) as db:
        snapshot = project.snapshot_of(db, str(root), view, None)
        record = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND kind='make'", (snapshot,)).fetchone()
        require(record, "plano de eventos ausente")
        context = json.loads(db.execute("SELECT context FROM project_run WHERE id=?", (snapshot,)).fetchone()[0])
        members = project.members_of(db, snapshot)
        generations, inputs = [], {}
        for m in members:
            gen = m["generation"]
            require(gen and project.generation_state(db, gen)[0] == "atual", "geração incompleta")
            row = db.execute("SELECT * FROM generation WHERE id=?", (gen,)).fetchone()
            generations.append((row, json.loads(row["provenance"])))
            proof.remember(inputs, [r[0] for r in db.execute("SELECT file FROM dependency WHERE generation=?", (gen,))])
    seen = discover(root, config)[0]
    require(seen == context["discovery"] and release()["release"] == context["compiler_release"],
            "perfil desatualizado")
    plan = json.loads(record["payload"])
    require(record["id"] == digest([snapshot, "make", None, plan, json.loads(record["inputs"])])
            and context["plans"] == [digest(plan)] and plan["origin"] == coordinator.ORIGIN
            and set(plan["planned_units"]) == {m["unit"] for m in members}, "plano divergente")
    if requested:
        require(str(contained(root, requested)) in plan["planned_units"], "unidade fora da construção")
    folder = Path(tempfile.mkdtemp(prefix="product-", dir=area))
    facts, objects, flags, final, dynamic, candidates = proof.execute(folder, cfg, seen["hbmk"], plan, inputs, names)
    abi = native.layout(folder, flags, layout_symbols)
    units = {}
    for row, data in generations:
        gen = row["id"]
        expected = hbmk.replay(area, row["unit"], plan["compiler_options"], cfg, plan)
        require(digest(expected) == row["profile"] == data["collection"]["profile"]
                and digest(data["collection"]["recipe"]) == digest(expected)
                and data["relation_digest"] == relation_digest(data, gen, row["profile"], row["unit"]),
                "receita da geração divergente")
        products = data["collection"]["products"]
        generated = [name for name in products if name.endswith(".c")]
        require(len(generated) == 1, "C ausente ou ambíguo")
        indexed = area / "runs" / str(gen) / "products" / generated[0]
        require(fingerprint(indexed) == products[indexed.name], "C indexado divergente")
        proof.remember(inputs, [indexed])
        source = folder / "work" / indexed.name
        obj = source.with_suffix(".o")
        rec = objects[str(obj)]
        replay = folder / f"replay-{gen}.o"
        run(["gcc", *flags, "-c", indexed, "-o", replay], folder)
        require(rec["source"] == str(source) and fingerprint(replay)["sha256"] == rec["before"],
                "objeto diferente do índice")
        tab, slots = proof.table(data, rec, abi, final, dynamic)
        consumer = dict(path=str(obj), source=str(source), indexed=str(indexed), replay=str(replay),
                        **fingerprint(obj))
        units[str(gen)] = dict(generation=gen, unit=row["unit"], recipe=row["profile"],
                               relations=data["relation_digest"], session=data["collection"]["run"],
                               consumer=consumer, table=tab, slots=slots)
    proof.join(units, objects, final)
    if names:
        archive.join(units, candidates)
    proof.remember(inputs, [p for p in folder.rglob("*") if p.is_file()])
    require(discover(root, config)[0] == seen, "receita alterada")
    binary = folder / "program"
    origin = ARCHIVE_ORIGIN if names else ORIGIN
    payload = dict(origin=origin, format=4 if names else 3, plan=record["id"], members=[dict(m) for m in members],
                   units=units, abi=abi, product=dict(path=str(binary), **fingerprint(binary)), **facts)
    # Independent copy binds all projection fields even after SQL re-keying.
    receipt = folder / "receipt.json"
    receipt.write_text(canonical([payload, inputs]))
    proof.remember(inputs, [receipt])
    identity = project.add_build(area, snapshot, "native", payload, inputs)
    return dict(snapshot=snapshot, build=identity, product=payload["product"], origin=origin,
                selected=sum(bool(s["selection"]) for u in units.values() for s in u["slots"].values()))


def query(db, root, namespace, members, args, native_id, answer):
    snapshot = answer["snapshot"]
    record = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND id=? AND kind='native'",
                        (snapshot, args.build)).fetchone()
    require(record and record["generation"] is None, "construção final ausente neste snapshot")
    payload, inputs = json.loads(record["payload"]), json.loads(record["inputs"])
    version = payload["format"]
    validate_identity(snapshot, args.build, payload, inputs)
    require(payload["members"] == [dict(m) for m in project.members_of(db, snapshot)],
            "membros de outra geração")
    plan = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND kind='make' AND id=?",
                      (snapshot, payload["plan"])).fetchone()
    require(plan and payload["plan"] == digest([snapshot, "make", None, json.loads(plan["payload"]),
                                               json.loads(plan["inputs"])]), "plano ausente ou divergente")
    require(payload["execution"]["protocol"] == 1 and
            json.loads(plan["payload"])["origin"] == coordinator.ORIGIN, "protocolo não aceito")
    answer.update(build=args.build, product=payload["product"], plan=payload["plan"], origin=payload["origin"],
                  version=version, control=payload["baseline"], allocated=payload["allocated"])
    changed = project.changed_inputs(inputs)
    if changed:
        return dict(answer, state="stale", changed=changed, first_missing="build-input")
    receipt = Path(payload["product"]["path"]).parent / "receipt.json"
    require(str(receipt) in inputs and receipt.read_text() ==
            canonical([payload, {k: v for k, v in inputs.items() if k != str(receipt)}]),
            "recibo independente divergente")
    units = payload["units"]
    evidence = {}
    for m in payload["members"]:
        gen = m["generation"]
        u = units.get(str(gen))
        require(u and (u["unit"], u["generation"]) == (m["unit"], gen), "geração fora da construção")
        data = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?", (gen,)).fetchone()[0])
        require(data["relation_digest"] == u["relations"] == relation_digest(data, gen, m["profile"], m["unit"]),
                "coleta divergente")
        require(u["recipe"] == m["profile"] and u["session"] == data["collection"]["run"],
                "receita ou sessão divergente")
        evidence[gen] = data
    selected = [m for m in members if m["generation"] in evidence]
    require(selected, "identidade fora da construção")
    body = None
    if native_id:
        native_id = native_id.partition("@")[0]
        local = project.token(namespace, selected[0]["generation"], native_id)
        require(scoped(local, args.build) == args.identity, "ID de outra construção ou unidade")
        if native_id.startswith("s"):
            body = int(native_id[1:])
            gen = selected[0]["generation"]
            require(str(body) in evidence[gen]["relations"]["scopes"], "escopo ausente")
            answer.update(body=args.identity)
    page = expression_origin.query(db, root, namespace, selected, args, native_id, answer, body=body)
    for item in page["rows"]:
        unit = units[str(item["generation"])]
        owners = {s["owner"] for s in item["selections"]}
        scopes = evidence[item["generation"]]["relations"]["scopes"]
        emission = None
        if len(owners) == 1:
            owner, = owners
            frame = scopes.get(str(owner))
            require(frame and frame["identity"] == owner, "escopo de emissão ausente")
            local = project.token(namespace, item["generation"], "s" + str(owner))
            emission = dict(frame, id=scoped(local, args.build))
        item.update(expression=item["id"], id=scoped(item["id"], args.build),
                    consumer=unit["consumer"], emission_scope=emission)
        roles = [s for s in item["selections"] if s["role"] == "C"]
        item["compiler_decision"] = item["decision"]
        item.update(installation=None, provider_source=None, dispatch=None)
        gap = "no-invocation" if item["kind"] != "call" else "compiler-selection"
        if item["kind"] == "call" and len(roles) == 1:
            slot = unit["slots"].get(str(roles[0]["symbol"]))
            gap = "symbol-slot"
            if slot:
                item.update(symbol=slot["symbol"], entry=slot["entry"], archive_coverage="unknown",
                            product_selection=slot["selection"])
                if version == 4:
                    item.update(archive_candidates=slot["archive_candidates"],
                                archive_coverage="marked-subset")
                gap = ("provider-source" if slot["selection"] else "external-relocation"
                       if not slot["entry"]["relocation"] else "static-link-proof")
        if item["product_selection"] and item["product_selection"].get("kind") != "archive":
            item["provider_source"] = physical(namespace, args.build, units, evidence, item["product_selection"])
            if item["provider_source"]:
                gap = "runtime-dispatch"
        item.update(first_missing=gap, decision="link-proven" if item["product_selection"] else "unknown")
    return page


def scoped(local, build):
    return local + "@" + digest([build, local])


def physical(namespace, build, units, evidence, claim):
    """Join the selected input to its own relocated table and native pFunc."""
    hits = []
    for unit in units.values():
        obj = unit["consumer"]
        if (obj["path"], obj["sha256"]) != (claim["object"], claim["object_sha256"]):
            continue
        gen = unit["generation"]
        data = evidence[gen]
        graph = data["relations"]
        for key, slot in unit["slots"].items():
            entry, symbol = slot["entry"], slot["symbol"]
            target = symbol.get("target")
            rel = entry["relocation"]
            if not (target and target == symbol.get("table_owner") and symbol["has_native"]
                    and symbol == data["symbols"][key] and symbol["slot"] == entry["slot"]
                    and entry["elf_symbol"] == claim["definition"] and rel and rel["kind"] == 1):
                continue
            scope = graph["scopes"].get(str(target))
            origin = graph["routine_origins"].get(str(target))
            token = data["origin_graph"].get(str(origin))
            point = scope and scope["position"]
            if not (point and scope["identity"] == target and token and token["kind"] == "physical"
                    and token["interval"] == [point["start"], point["end"]]
                    and all(token[k] == point[k] for k in ("file", "line", "column"))):
                continue
            hits.append(dict(scope, id=scoped(project.token(namespace, gen, "s" + str(target)), build),
                             unit=unit["unit"], generation=gen, recipe=unit["recipe"],
                             session=unit["session"], origin=origin,
                             symbol_id=key, symbol=symbol, entry=entry, consumer=obj))
    return hits[0] if len(hits) == 1 else None
