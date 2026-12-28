"""Read-only proposals over A. No source scanning for language decisions."""
from difflib import unified_diff
from hashlib import sha256
import json
from time import perf_counter

from diagnostics import boundaries
import project
from workspace import contained


def preview(db, ns, root, members, args, answer):
    started = perf_counter()

    def stop(code, reason, evidence=None):
        if evidence is None:
            evidence = dict(destination=args.to, limit=args.limit, diagnostics=answer["diagnostics"])
        answer.update(rule=code, location=args.at, action=reason, evidence=evidence,
                      alternatives=answer.get("candidates", []))
        return dict(answer, decision="refused", first_missing=reason)

    if answer["state"] != "current" or answer["diagnostics_observed"]:
        return stop("profile.incomplete", "Recompile todas as unidades deste perfil e selecione o snapshot corrente.")
    path = contained(root, args.at[0])
    line, column = map(int, args.at[1:])
    new = args.to
    if not (new.isascii() and new.isidentifier() and len(new) <= 31):
        return stop("interface.identifier", "Use identificador ASCII curto e valide a grafia no compilador.")
    found = []
    for g, member in members.items():
        if member["unit"] == str(path):
            for row in db.execute("""SELECT * FROM declaration WHERE generation=?
                    AND file=? AND line=? AND column_number=? AND category IN ('LOCAL','PARAMETER')""",
                                  (g, str(path), line, column)):
                found.append((row, False))
            for row in db.execute("""SELECT * FROM scope WHERE generation=? AND file=?
                    AND line=? AND column_number=? AND visibility='static' AND category='FUNCTION'""",
                                  (g, str(path), line, column)):
                found.append((row, True))
    if len(found) != 1:
        answer["candidates"] = [dict(row) for row, _ in found]
        return stop("binding.ambiguous", "Selecione o início de uma declaração física única no PRG. Confira expansão e perfil.")
    (decl, static), = found
    g, key = decl["generation"], decl["identity"]
    relative = str(path.relative_to(root))
    answer.update(unit=relative, generation=g, recipe=members[g]["profile"],
                  declaration=dict(id=project.token(ns, g, f"s{key}" if static else key), name=decl["name"],
                                   category=decl["category"], owner=relative if static else decl["owner"]))
    if path.resolve() != path:
        return stop("interface.path", "Escolha um arquivo físico sem links.")
    evidence = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()[0])
    if not static and db.execute("SELECT 1 FROM capture WHERE generation=? AND target=?", (g, key)).fetchone():
        return stop("binding.capture", "Captura por bloco. Confira a célula e os ambientes destacados.")
    limits = list(boundaries(evidence))
    answer["boundaries"] = limits
    for code, action, facts in limits:
        if code != "coverage.opcode":
            return stop(code, action, facts)
    if evidence.get("incomplete_origins") != [] or evidence.get("pp_calls") != []:
        return stop("pp.indirect", "Origem indireta. Inspecione a regra, o disparo e todos os consumidores.")
    for table in ("declaration", "scope", "invocation"):
        matches = db.execute(f"SELECT * FROM {table} WHERE generation=? AND name=?",
                      (g, new.upper())).fetchall()
        if matches:
            return stop("conflict.name", "Nome ocupado na unidade. Confira colisão e sombreamento neste perfil.",
                        [dict(row) for row in matches])
    if any(rule.get("name", "").upper() == new.upper() for rule in evidence["rule_timeline"]
           if rule.get("name")):
        return stop("conflict.rule", "Destino participa de regra PP. Confira a expansão no perfil.")
    if not decl["name"].isascii():
        return stop("interface.encoding", "Confira a codificação do identificador original.")
    sites = [(decl, "declaration")]
    if static:
        for use in db.execute("SELECT * FROM invocation WHERE generation=? AND (target=? OR name=?)",
                              (g, key, decl["name"])):
            if use["target"] != key or use["deferred"] or not use["local_entry"]:
                return stop("binding.target", "Confira a ligação local de todas as chamadas e referências.")
            sites.append((use, use["kind"]))
    else:
        uses = db.execute("SELECT * FROM reference WHERE generation=? AND identity=?", (g, key))
        sites.extend((r, r["access"]) for r in uses)
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    revision, = db.execute("SELECT revision FROM dependency WHERE generation=? AND file=?",
                           (g, str(path))).fetchone()
    if digest != revision:
        return stop("profile.stale", "Arquivo alterado durante a consulta. Atualize o índice.")
    for gap in db.execute("SELECT start,end FROM position_gap WHERE generation=? AND file=?", (g, str(path))):
        if data[gap["start"]:gap["end"]].upper() in (decl["name"].encode(), new.upper().encode()):
            return stop("binding.gap", "Resolva a ocorrência sem vínculo antes de propor a troca.")
    edits, previous = [], 0
    for site, role in sorted(sites, key=lambda pair: pair[0]["start"]):
        if role == "U":
            return stop("coverage.access", "Confira o acesso sem papel determinado.")
        a, b = site["start"], site["end"]
        old = data[a:b]
        if (site["file"] != str(path) or not previous <= a < b <= len(data)
                or old.upper() != decl["name"].encode()
                or data.count(b"\n", 0, a) + 1 != site["line"]
                or a - data.rfind(b"\n", 0, a) != site["column_number"]):
            return stop("binding.position", "Confira origem PP, sobreposição e coluna física em bytes.")
        edits.append(dict(start=a, end=b, line=site["line"], column=site["column_number"],
                          before=old.decode("ascii"), after=new, reason=role,
                          binding=answer["declaration"]["id"]))
        previous = b
    if len(edits) > args.limit:
        return stop("interface.page", "Proposta excede a página. Aumente --limit até 100 ou revise manualmente.")
    changed = data
    for edit in reversed(edits):
        changed = changed[:edit["start"]] + new.encode() + changed[edit["end"]:]
    try:
        diff = "".join(unified_diff(data.decode().splitlines(True), changed.decode().splitlines(True),
                                    "a/" + relative, "b/" + relative))
    except UnicodeDecodeError:
        return stop("interface.utf8", "Confira a codificação. A prévia requer UTF-8.")
    return dict(answer, decision="review", files=[dict(path=relative, sha256=digest)],
                intervals="bytes [start,end) zero-based, line/column one-based bytes",
                rows=edits, observed=len(edits), diff=diff,
                first_missing="Confira usos indiretos e outros perfis. Recompile e compare vínculos antes de aceitar.",
                composition_ms=round(1000 * (perf_counter() - started), 4))
