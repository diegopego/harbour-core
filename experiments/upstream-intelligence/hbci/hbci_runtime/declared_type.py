"""Project native declaration facts for the current snapshot."""
import json

import project
from live import declaration_seal, digest, rows_at
from transport import require
from workspace import contained


def query(db, root, namespace, members, args, native_id, answer):
    position = None
    if args.at:
        path, line, column = args.at
        position = (str(contained(root, path)), int(line), int(column))
        require(min(position[1:]) > 0, "linha e coluna devem ser positivas")
    else:
        require(native_id and native_id.isdigit(), "use uma identidade de declaração de variável")
    hits = []
    for member in members:
        generation = member["generation"]
        rows = (rows_at(db, "declaration", generation, position) if position else
                db.execute("SELECT * FROM declaration WHERE generation=? AND identity=?",
                           (generation, int(native_id))))
        for row in rows:
            if row["category"] in ("LOCAL", "PARAMETER"):
                hits.append((member, row))
    result = []
    for member, row in hits:
        generation = row["generation"]
        data = db.execute("SELECT provenance,recipe FROM generation WHERE id=?", (generation,)).fetchone()
        evidence, recipe = json.loads(data["provenance"]), json.loads(data["recipe"])
        require(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='declaration_receipt'").fetchone(),
                "índice sem recibo de declaração, reindexe em novo estado")
        receipt = db.execute("SELECT seal FROM declaration_receipt WHERE generation=?", (generation,)).fetchone()
        require(receipt and digest(recipe) == member["profile"] and
                receipt[0] == declaration_seal(db, generation, member["profile"], member["unit"], evidence),
                "declaração indexada divergente ou sem recibo, reindexe em novo estado")
        fact = evidence.get("declared_types", {}).get(str(row["identity"]), {"state": "unknown"})
        item = dict(id=project.token(namespace, generation, row["identity"]),
                    owner_id=project.token(namespace, generation, f"s{row['owner_id']}"),
                    owner=row["owner"], name=row["name"], kind=row["category"],
                    site=project.site(row), unit=member["unit"], generation=generation,
                    recipe=member["profile"], transport=evidence.get("transport"),
                    producer=recipe["compiler"]["sha256"], declaration=fact)
        if args.details:
            graph = evidence.get("origin_graph", {})
            nodes = {}
            pending = [str(p["origin"]) for p in fact.get("endpoints", []) if p["origin"]]
            while pending:
                key = pending.pop()
                if key not in nodes:
                    nodes[key] = graph[key]
                    pending.extend(str(child) for child in nodes[key].get("inputs", []) if child)
            item.update(type_origins=nodes, invocation=evidence["collection"]["argv"])
        result.append(item)
    resolution = "unknown"
    if len(result) > 1:
        resolution = "conflict"
    elif result:
        resolution = result[0]["declaration"]["state"]
    return dict(answer, resolution=resolution, observed=len(result), rows=result)
