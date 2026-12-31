"""Physical projection of session-local frontend observations."""
import json

import project
from live import digest
from transport import require
from workspace import contained


def query(db, root, namespace, members, args, native_id, answer, *, body=None):
    if args.at:
        path, line, col = args.at
        file, line, col = str(contained(root, path)), int(line), int(col)
        require(min(line, col) > 0, "posição inválida")
    elif body is None:
        require(native_id.startswith("e") and native_id[1:].isdigit(), "use ID de expressão")
    hits = []
    for member in members:
        gen = member["generation"]
        data = db.execute("SELECT provenance FROM generation WHERE id=?", (gen,)).fetchone()
        evidence = json.loads(data[0])
        session = evidence["collection"]["run"]
        require(evidence["expression_session"] == session and
                digest([session, member["profile"], evidence["expression_origins"]]) == evidence["expression_digest"],
                "expressões de outra coleta ou adulteradas")
        for key, row in evidence["expression_origins"].items():
            point = row["site"]
            if args.at:
                if not (point and point["file"] == file and point["line"] == line and
                        0 <= col - point["column"] < point["end"] - point["start"]):
                    continue
            elif body is not None:
                # Creation can precede the opening of the emitting block.
                if {selection["owner"] for selection in row["selections"]} != {body}:
                    continue
            elif native_id != "e" + key:
                continue
            item = dict(row, id=project.token(namespace, gen, "e" + key), unit=member["unit"],
                        generation=gen, recipe=member["profile"], transport=evidence["transport"],
                        session=evidence["expression_session"], execution="not-observed")
            if args.action in ("call-relations", "product-provider"):
                from call_relations import describe
                if not any(step["phase"] == "call" for step in row["steps"]):
                    continue
                item.update(describe(db, namespace, answer["snapshot"], item, evidence, int(key)))
            if args.details:
                graph, nodes = evidence["origin_graph"], {}
                pending = [row["origin"]]
                if args.action == "call-relations":
                    pending.extend(evidence["origin_graph"])
                while pending:
                    node = pending.pop()
                    if node and str(node) not in nodes:
                        nodes[str(node)] = graph[str(node)]
                        pending.extend(graph[str(node)].get("inputs", []))
                item.update(origins=nodes, invocation=evidence["collection"]["argv"])
            hits.append(item)
    page = dict(answer, rows=hits, observed=len(hits),
                resolution="ambiguous" if len(hits) > 1 else "observed" if hits else "unknown",
                first_missing=None if hits else "physical-expression")
    if args.action == "call-relations":
        from guard import publish
        return publish(page)
    return page
