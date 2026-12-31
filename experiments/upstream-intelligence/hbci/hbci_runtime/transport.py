"""Validate the observer stream and project its native identities."""
from bisect import bisect_right
from collections import Counter
import errno
import os

from build import sha
from authority import OBSERVER_ABI, constant, spelling

READABLE_ABIS = (OBSERVER_ABI,)


class Rejected(ValueError):
    pass


def require(test, message):
    if not test:
        raise Rejected(message)


def text(encoded):
    return bytes.fromhex(encoded).decode("utf-8")


def checksum(payload):
    state = 2166136261
    for value in payload:
        state = ((state ^ value) * 16777619) & 0xffffffff
    return f"{state:08x}"


def absolute(cwd, path):
    require(path and "\x00" not in path, "caminho nativo inválido")
    return os.path.join(cwd, path)


def expression_rows(traces, expressions, bindings, calls, messages, owners, tokens, location):
    """Correlate native handles while still in one compiler invocation."""
    rows = {}
    for key, (owner, token) in expressions.items():
        steps = traces[key]
        phases = [s["phase"] for s in steps]
        outcomes = [s for s in steps if s["phase"] == "reduce-out"]
        changes = [s for s in outcomes if s["type"] != constant("HB_ET_FUNCALL")]
        discarded = [p for p in phases if p.startswith("discard-")]
        selected = calls.get(key, [])
        bound = bindings.get(key, [])
        sends = [s for s in steps if s["phase"] == "message"]
        decision, missing = "unobserved", "binding-or-transformation"
        if changes:
            decision, missing = "reduced", "result-emission"
        elif selected:
            decision, missing = "symbol-selected", "runtime"
        elif sends:
            decision, missing = "message", "runtime-dispatch"
        elif bound:
            decision, missing = "bound", "runtime"
        elif outcomes:
            decision, missing = "preserved-at-reduction", "symbol-selection"
        if discarded:
            decision, missing = discarded[-1], "discarded-before-emission"
        rows[key] = dict(owner_id=owner, owner=owners.get(owner, {}).get("name"),
                         token=token, site=location(token), origin=tokens[token][-1] or None,
                         expanded=tokens[token][3].decode(errors="backslashreplace"),
                         steps=steps, decision=decision, first_missing=missing,
                         bindings=bound, selections=selected, retired=True)

    # Only close a preview obligation with its own native witness.
    closed = {}
    emitted = {(m["owner"], m["token"], m["name"]) for m in messages}
    for key, row in rows.items():
        steps = row["steps"]
        if row["decision"] == "reduced" and steps[-1]["type"] == constant("HB_ET_STRING"):
            if (steps[-1]["literal"] is not None and steps[0]["type"] == constant("HB_ET_FUNCALL") and steps[1]["phase"] == "call"
                    and steps[-1]["phase"] == "reduce-out" and not row["selections"] and not row["bindings"]):
                closed[key] = "reduced"
        if row["decision"] == "message" and steps[0]["type"] == constant("HB_ET_SEND"):
            peer = steps[-1]["peer"]
            receiver = rows.get(peer)
            if (receiver and steps[-1]["phase"] == "message"
                    and receiver["owner_id"] == row["owner_id"]
                    and (row["owner_id"], row["token"], row["expanded"]) in emitted
                    and receiver["steps"][0]["type"] == constant("HB_ET_VARIABLE")
                    and any(s["phase"] == "check-method" and s["peer"] == key and
                            s["type"] == constant("HB_ET_VARREF") for s in receiver["steps"])
                    and any(b["role"] == b["emitted"] == "A" for b in receiver["bindings"])):
                closed[key] = "message"
    return rows, closed


def decode(payload, run, recipe, status, *, preview=False):
    lines = payload.splitlines(keepends=True)
    require(len(lines) >= 3 and all(line.endswith(b"\n") for line in lines), "fluxo truncado")
    footer = lines[-1].decode("ascii").strip().split("\t")
    require(footer == ["end", str(len(lines) - 1), checksum(b"".join(lines[:-1])), str(status)],
            "fim, contagem, checksum ou status incompatível")
    version = next((v for v in READABLE_ABIS if lines[0] == f"begin\t{v}\t{run}\tcompiler-prg\n".encode()), None)
    require(version is not None, "versão, início ou execução incompatível")

    ids, origin_graph = set(), {}
    documents, tokens, owners, variables, expressions = {}, {}, {}, {}, {}
    references, live, modules, emissions, reports = [], set(), [], [], []
    captures, open_captures, symbols, calls, rewrites = {}, set(), {}, [], {}
    block_gaps, messages, table_slots = [], [], set()
    emission_sites, final_positions, block_positions, arguments = set(), {}, {}, {}
    open_owners, open_vars, pursued, outside = set(), set(), set(), {}
    include_paths, defines, misses, configs = [], [], [], []
    value_frames = {}
    counters = Counter()
    declared_types = {}
    previous_declaration = None
    openings, timeline, initial_modes, mode_changes = [], [], [], []
    rules, active_rules, expansions = {}, set(), {}
    previews = {}
    traces, reductions, bound, selected = {}, set(), {}, {}

    dynamic, dynamic_uses = [], Counter()
    widths = {"transition": 9, "transitions": 1, "file": 11, "bytes": 3, "close": 1, "miss": 4, "include-path": 1,
              "pp-rule": 5, "pp-rule-end": 3, "pp-expand": 5, "pp-preview": 6, "pp-capture-count": 2,
              "define": 2, "config": 4, "mode-initial": 1, "pragma-gc": 4, "module": 1, "token": 6, "pp-leaf": 4, "pp-step": 5, "owner": 5, "routine": 6, "decl": 5, "decl-end": 1, "owner-end": 1, "outside": 4 if version >= 5 else 2,
              "variable-declaration": 4, "alias-access": 8, "message-receiver": 2,
              "expr": 3, "bind": 8, "rewrite": 2, "table-slot": 4, "message": 7,
              "capture": 4, "capture-end": 1, "capture-slot": 2, "block-gap": 1, "symbol": 2, "symbol-end": 3, "invoke": 5 if version >= 6 else 4, "call-argument": 3, "pcode-final": 6 if version >= 7 else 5, "retire": 1, "emit": 2, "result": 2}

    if preview:
        widths.update({"lexeme": 4, "obligation": 1, "discard-iif": 0,
                       "eliminated": 1, "coverage": 9, "callee": 2, "pp-output": 4})
        proof = dict(lexeme=[], obligation=[], eliminated=[], binding=[], pp=[], callee=[], outputs={})
    if version >= 11:
        widths["declared-type"] = 6
    if version >= 9:
        widths.update({"value-frame": 4, "value-local": 3, "instruction": 4})

    def new(value):
        number = int(value)
        require(number > 0 and number not in ids, "ID nativo duplicado")
        ids.add(number)
        return number

    def ancestor(parent, child):
        while child and child != parent:
            child = owners[child]["parent"]
        return child == parent

    def context(fields):
        parent, line = map(int, fields)
        require((parent == line == 0) or
                (parent in documents and not documents[parent]["closed"] and line > 0),
                "contexto de abertura do PP incompatível")
        return dict(parent=parent or None, line=line or None)

    structural, edges, returns, formal_ids, dispatch = set(), [], [], {}, {}
    inputs = {}
    relation_events = dict(provider=2, input=3, structural=1, edge=6, formal=3, returned=4, dispatch=4)
    sends, members, matches = {}, [], {}
    relation_events.update({"send": 2, "send-input": 5, "member": 3, "matched-input": 2})
    widths.update(relation_events, relations=1)
    relation_seal = None
    current_call = None
    for raw in lines[1:-1]:
        kind, *fields = raw[:-1].decode("ascii").split("\t")
        require(len(fields) == widths.get(kind), f"registro inválido: {kind}")
        counters[kind] += 1
        if preview:
            if kind in ("lexeme", "obligation", "eliminated", "callee"):
                proof[kind].append(tuple(map(int, fields)))
            elif kind == "pp-output":
                event, trigger, literal = map(int, fields[:3])
                require(event in expansions and event not in proof["outputs"] and
                        trigger == expansions[event]["origin"] and literal in origin_graph,
                        "expansão do PP sem origem de entrada ou literal")
                proof["outputs"][event] = (literal, bytes.fromhex(fields[3]))
            elif kind == "coverage":
                require(raw == lines[-2] and counters[kind] == 1, "selo de cobertura fora de ordem")
                for event, total in zip(("lexeme", "obligation", "bind", "discard-iif", "eliminated",
                                         "pp-expand", "pp-output", "callee", "pp-step"),
                                        fields, strict=True):
                    require(counters[event] == int(total), "perda antes do fechamento: " + event)
            elif kind in ("config", "pragma-gc"):
                proof["pp"].append((kind, *fields))
            elif kind == "bind":
                proof["binding"].append(fields)
        adjacent_declaration = previous_declaration
        previous_declaration = None
        if kind != "call-argument":
            current_call = None
        if kind == "file":
            entry = new(fields[0])
            path = absolute(recipe["cwd"], text(fields[1]))
            stamp = list(map(int, fields[2:9]))
            openings.append(dict(kind="open", entry=entry, file=path, **context(fields[9:])))
            documents[entry] = dict(path=path, stamp=stamp, data=bytearray(), closed=False)
        elif kind == "bytes":
            entry, offset = map(int, fields[:2])
            doc = documents[entry]
            chunk = bytes.fromhex(fields[2])
            require(not doc["closed"] and offset == len(doc["data"]) and 0 < len(chunk) <= 1024,
                    "fragmento de arquivo fora de sequência")
            doc["data"].extend(chunk)
        elif kind == "close":
            doc = documents[int(fields[0])]
            require(not doc["closed"] and len(doc["data"]) == doc["stamp"][2],
                    "fechamento de arquivo incompatível")
            doc["closed"] = True
            doc["lines"] = [-1, *(i for i, b in enumerate(doc["data"]) if b == 10)]
        elif kind == "miss":
            path, error = absolute(recipe["cwd"], text(fields[0])), int(fields[1])
            require(error in (errno.ENOENT, errno.ENOTDIR), "abertura do PP sem prova de ausência")
            misses.append(dict(path=path, errno=error))
            openings.append(dict(kind="miss", file=path, errno=error, **context(fields[2:])))
        elif kind == "include-path":
            include_paths.append(absolute(recipe["cwd"], text(fields[0])))
        elif kind == "define":
            defines.append([text(fields[0]), text(fields[1])])
        elif kind == "config":
            configs.append(list(map(int, fields)))
        elif kind == "mode-initial":
            initial_modes.append(int(fields[0]))
        elif kind == "pragma-gc":
            previous, effective, line = int(fields[0]), int(fields[1]), int(fields[3])
            path = absolute(recipe["cwd"], text(fields[2]))
            require(effective in range(4) and line > 0 and
                    any(doc["path"] == path and not doc["closed"] for doc in documents.values()),
                    "pragma de emissão sem contexto de fonte observado")
            mode_changes.append(dict(file=path, line=line, previous=previous, effective=effective))
        elif kind == "module":
            modules.append(absolute(recipe["cwd"], text(fields[0])))
        elif kind == "pp-rule":
            rule, category, action, name, site = fields
            rule, site = new(rule), int(site)
            require(category in ("define", "command", "translate") and
                    action in ("install", "preexisting") and (not site or site in origin_graph),
                    "instalação de regra incompatível")
            active_rules.add(rule)
            rules[rule] = dict(rule=rule, category=category, action=action,
                               name=bytes.fromhex(name).decode("utf-8", errors="backslashreplace"),
                               origin=site or None)
            timeline.append(rules[rule])
        elif kind == "pp-rule-end":
            rule, action, site = fields
            rule, site = int(rule), int(site)
            require(rule in active_rules and action in ("replace", "remove", "release") and
                    (not site or site in origin_graph), "remoção de regra incompatível")
            active_rules.remove(rule)
            timeline.append(dict(rule=rule, action=action, origin=site or None))
        elif kind == "pp-expand":
            event, rule, site = new(fields[0]), int(fields[1]), int(fields[2])
            exact, line = map(int, fields[3:])
            require(rule in active_rules and (not site or site in origin_graph) and exact in (0, 1) and line >= 0,
                    "expansão de regra incompatível")
            expansions[event] = dict(expansion=event, rule=rule, action="expand", origin=site or None,
                                    exact=bool(exact), compiler_line=line or None)
            timeline.append(expansions[event])
        elif kind == "pp-preview":
            expansion, label, marker, partition, length, value = fields
            expansion, marker, partition, length = map(int, (expansion, marker, partition, length))
            raw_value = bytes.fromhex(value)
            require(expansion in expansions and length >= 0 and len(raw_value) == min(256, length) and
                    ((label == "capture" and marker > 0 and partition > 0) or
                     (label in ("matched", "result") and marker == partition == 0)),
                    "prévia de expansão incompatível")
            previews.setdefault(expansion, []).append(dict(kind=label, marker=marker or None,
                partition=partition or None, text=raw_value.decode("utf-8", errors="backslashreplace"),
                bytes=length, truncated=len(raw_value) < length))
        elif kind == "pp-capture-count":
            expansion, total = map(int, fields)
            records = previews.get(expansion, [])
            require([record["kind"] for record in records[:2]] == ["matched", "result"] and total >= 0 and
                    len(records) == min(total, 16) + 2 and all(record["kind"] == "capture" for record in records[2:]),
                    "contagem de marcadores incompatível")
            records[0]["capture_total"] = total
        elif kind == "pp-leaf":
            entry, file_id, offset = new(fields[0]), int(fields[1]), int(fields[2])
            raw_bytes = bytes.fromhex(fields[3])
            require(file_id in documents and offset >= 0 and raw_bytes,
                    "fragmento do PP incompatível")
            origin_graph[entry] = dict(kind="physical", source=file_id, offset=offset, bytes=fields[3])
        elif kind == "pp-step":
            entry, left, right = new(fields[0]), int(fields[2]), int(fields[3])
            step, expansion = fields[1], int(fields[4])
            require(step in ("argument", "literal", "define", "translate", "command", "join") and
                    all(not child or child in origin_graph for child in (left, right)) and
                    (step not in ("argument", "literal") or not right), "aresta de origem do PP incompatível")
            if step in ("define", "translate", "command"):
                require(expansion in expansions and (right or None) == expansions[expansion]["origin"] and
                        step == rules[expansions[expansion]["rule"]]["category"], "expansão de origem incompatível")
            else:
                require(not expansion, "identidade de expansão inesperada")
            origin_graph[entry] = dict(kind=step, inputs=[left or None, right or None],
                                       **(dict(expansion=expansion) if expansion else {}))
        elif kind == "token":
            entry = new(fields[0])
            file_id, offset = map(int, fields[1:3])
            origin = bytes.fromhex(fields[3])
            lineage = int(fields[5])
            require(not lineage or lineage in origin_graph, "trilha de origem pendente")
            if file_id:
                require(file_id in documents and offset >= 0 and origin, "origem pendente")
                require(origin_graph.get(lineage) ==
                        dict(kind="physical", source=file_id, offset=offset, bytes=fields[3]),
                        "bytes da origem incompatíveis com a revisão")
            else:
                require(offset == -1 and not origin, "origem indireta incompatível")
            tokens[entry] = (file_id, offset, origin, bytes.fromhex(fields[4]), lineage)
        elif kind == "owner":
            entry = new(fields[0])
            parent, site = map(int, fields[1:3])
            category = fields[3]
            require((not parent or parent in open_owners) and (not site or site in tokens) and
                    category in ("MODULE", "IMPLICIT", "BLOCK") and
                    (category == "BLOCK" or not (parent or site)), "proprietário incompatível")
            owners[entry] = dict(parent=parent or None, token=site or None,
                                 category=category, name=text(fields[4]), static=None)
            open_owners.add(entry)
        elif kind == "routine":
            entry, token = map(int, fields[:2])
            category, static, name, visibility = fields[2:]
            require(entry in open_owners and owners[entry]["category"] == "IMPLICIT" and
                    (not token or token in tokens) and static in ("0", "1") and
                    category in ("FUNCTION", "PROCEDURE") and
                    visibility in ("static", "public", "init", "exit"), "rotina incompatível")
            owners[entry].update(token=token or None, category=category, static=bool(int(static)),
                                 name=text(name), visibility=visibility)
        elif kind == "owner-end":
            entry = int(fields[0])
            require(entry in open_owners, "fim de proprietário incompatível")
            open_owners.remove(entry)
        elif kind == "decl":
            entry, owner, token, slot = new(fields[0]), *map(int, fields[1:4])
            category = fields[4]
            require(owner in open_owners and token in tokens and slot > 0 and
                    category in ("PARAMETER", "LOCAL", "BLOCK_PARAMETER", "FUNCTION_STATIC", "MODULE_STATIC"), "declaração pendente ou incompatível")
            variables[entry] = (owner, token, slot, category)
            open_vars.add(entry)
            previous_declaration = entry
        elif kind == "declared-type":
            entry, token_code, parser_code = map(int, fields[:3])
            first, last = map(int, fields[4:])
            require(entry == adjacent_declaration and variables[entry][3] in ("LOCAL", "PARAMETER", "MODULE_STATIC"),
                    "identidade da declaração de tipo incompatível")
            token_name = recipe.get("declared_type_tokens", {}).get(str(token_code))
            require(0 <= parser_code <= 255 and
                    ((token_name and first in tokens and last in tokens and first <= last) or
                     (token_code == 0 and first == last == 0 and not fields[3])),
                    "evidência da sintaxe de tipo incompatível")
            declared_types[entry] = dict(state="explicit" if token_code else "absent",
                                         token=token_name, parser_code=chr(parser_code),
                                         class_name=text(fields[3]) or None, first=first, last=last)
        elif kind == "decl-end":
            entry = int(fields[0])
            require(entry in open_vars, "fim de declaração incompatível")
            open_vars.remove(entry)
        elif kind == "expr":
            entry, owner, token = new(fields[0]), *map(int, fields[1:])
            require((not owner or owner in open_owners) and token in tokens, "expressão pendente")
            expressions[entry] = (owner, token)
            traces[entry] = []
            live.add(entry)
        elif kind == "matched-input":
            event, origin = map(int, fields)
            require(not preview and event in expansions and origin in origin_graph, "entrada de PP sem origem")
            matches.setdefault(event, []).append(origin)
        elif kind == "member":
            token = int(fields[0])
            require(not preview and token in tokens, "declaração sem token")
            members.append(dict(token=token, declaring_class=text(fields[1]), selector=text(fields[2]),
                                origin=tokens[token][-1] or None))
        elif kind == "send":
            parent, receiver = map(int, fields)
            require(not preview and parent in live and parent not in sends and
                    traces[parent][0]["type"] == constant("HB_ET_SEND") and
                    (not receiver or (receiver in live and receiver != parent and
                                      expressions[receiver][0] == expressions[parent][0])), "envio inválido")
            sends[parent] = dict(receiver=receiver or None, arguments=[])
        elif kind == "send-input":
            parent, position, role, child, literal = fields
            parent, position, child = int(parent), int(position), int(child)
            require(parent in live and parent in sends and position == len(sends[parent]["arguments"]) + 1
                    and role in ("function_ref", "codeblock", "omitted", "nil", "reference", "variadic", "expression")
                    and (not child or (child in live and child != parent and
                                       expressions[parent][0] == expressions[child][0]))
                    and (literal == "-" or len(bytes.fromhex(literal)) <= 256), "entrada de envio inválida")
            sends[parent]["arguments"].append(dict(position=position, role=role, child=child or None,
                                                  literal_hex=None if literal == "-" else literal))
        elif kind == "structural":
            key = int(fields[0])
            require(not preview and key in live and len(traces[key]) == 1 and key not in structural,
                    "cadastro estrutural inválido")
            structural.add(key)
        elif kind == "edge":
            role = fields[0]
            parent, child, owner, site, position = map(int, fields[1:])
            require(parent in live and child in live and parent != child and
                    expressions[child] == (owner, site) and expressions[parent][0] == owner and
                    ((role in ("push", "argument") and position > 0) or
                     (role in ("left", "right", "receiver", "assigned") and position == 0)),
                    "extremos da relação incompatíveis")
            edges.append(dict(parent=parent, child=child, role=role, position=position))
        elif kind == "formal":
            owner, key, position = map(int, fields)
            require(key in open_vars and variables[key] == (owner, variables[key][1], position, "PARAMETER")
                    and position not in formal_ids.setdefault(owner, {}), "formal incompatível")
            formal_ids[owner][position] = key
        elif kind == "returned":
            owner, child, site, keyword = map(int, fields)
            require(owner in open_owners and child in live and expressions[child] == (owner, site)
                    and keyword in tokens, "retorno incompatível")
            returns.append(dict(owner=owner, child=child, keyword=keyword))
        elif kind == "provider":
            symbol, owner = map(int, fields)
            require(symbol in symbols and not symbols[symbol]["closed"] and owner in open_owners
                    and "table_owner" not in symbols[symbol], "provedor de tabela inválido")
            symbols[symbol]["table_owner"] = owner
        elif kind == "input":
            parent, pos = map(int, fields[:2])
            group = inputs.setdefault(parent, [])
            require(parent in live and pos == len(group) + 1, "posição de entrada inválida")
            group.append(dict(position=pos, role=fields[2]))
        elif kind == "dispatch":
            key, arity, macro = map(int, fields[:3])
            require(key in live and arity >= 0 and macro in (0, 1) and fields[3] in ("result", "discard"),
                    "emissão inválida")
            dispatch.setdefault(key, []).append(dict(count=arity, macro=bool(macro), use=fields[3]))
        elif kind == "relations":
            require(counters[kind] == 1 and int(fields[0]) == sum(counters[k] for k in relation_events),
                    "perda de relação nativa")
            relation_seal = int(fields[0])
        elif kind == "transition":
            session, key, owner, site, phase, code, description, peer, literal = fields
            key, peer, code = int(key), int(peer), int(code)
            require(session == run and key in live and expressions[key] == (int(owner), int(site))
                    and (not peer or peer in live), "identidade, origem ou dono de expressão divergente")
            trail = traces[key]
            require((phase == "create") == (not trail) and phase in
                    ("create", "call", "function-ref", "reduce-in", "reduce-out", "check-method",
                     "message", "discard-true", "discard-false"), "fase de expressão incompatível")
            if phase == "reduce-in":
                require(key not in reductions and code == constant("HB_ET_FUNCALL"), "redução incompatível")
                reductions.add(key)
            elif phase == "reduce-out":
                require(key in reductions, "resultado sem entrada de redução")
                reductions.remove(key)
            require(literal == "-" or (phase == "reduce-out" and code == constant("HB_ET_STRING")
                                       and len(bytes.fromhex(literal)) <= 64), "literal incompatível")
            trail.append(dict(phase=phase, type=code, description=text(description), peer=peer or None,
                              literal=None if literal == "-" else literal))
        elif kind == "transitions":
            require(counters[kind] == 1 and int(fields[0]) == counters["transition"],
                    "perda de transição de expressão")
        elif kind == "retire":
            entry = int(fields[0])
            require(entry in live, "fim de expressão incompatível")
            require(traces[entry] and entry not in reductions, "trilha de expressão incompleta")
            live.remove(entry)
        elif kind == "outside":
            expression, scope = map(int, fields[:2])
            require(expression in live, "resolução fora do recorte sem expressão viva")
            outside.setdefault(expression, Counter())[scope] += 1
            if version >= 5:
                access = fields[2]
                require(access in "RWAMQ" and len(access) == 1, "papel de variável incompatível")
                dynamic_uses[expression, scope, access, text(fields[3])] += 1
        elif kind == "variable-declaration":
            owner, token, scope = map(int, fields[:3])
            require(version >= 5 and owner in open_owners and token in tokens,
                    "declaração dinâmica incompatível")
            dynamic.append(dict(owner=owner, token=token, kind="declaration", scope=scope,
                                name=text(fields[3])))
        elif kind == "alias-access":
            owner, token = map(int, fields[:2])
            category, name, alias, form, number, opcode = fields[2:]
            require(version >= 5 and owner in open_owners and (not token or token in tokens) and
                    form in ("number", "name", "expression") and category in
                    ("alias_observed",),
                    "acesso por alias incompatível")
            dynamic.append(dict(kind=category, owner=owner, token=token, name=text(name),
                                alias=text(alias) if form == "name" else int(number) if form == "number" else None,
                                alias_form=form, opcode=int(opcode)))
        elif kind == "rewrite":
            left, read = map(int, fields)
            require(left in live and read in live and left != read and left not in rewrites and
                    tokens[expressions[left][1]][3] == tokens[expressions[read][1]][3],
                    "reescrita nativa incompatível")
            rewrites[left] = read
        elif kind == "capture":
            entry = new(fields[0])
            holder, target, slot = map(int, fields[1:])
            require(holder in open_owners and owners[holder]["category"] == "BLOCK" and
                    target in open_vars and slot < 0 and variables[target][3] in ("LOCAL", "PARAMETER") and
                    ancestor(variables[target][0], holder),
                    "descritor de captura incompatível")
            captures[entry] = dict(identity=entry, holder=holder, target=target, slot=slot, emitted_slot=None)
            open_captures.add(entry)
        elif kind == "capture-slot":
            entry, slot = map(int, fields)
            require(entry in open_captures and captures[entry]["emitted_slot"] is None and slot > 0,
                    "slot emitido de captura incompatível")
            captures[entry]["emitted_slot"] = slot
        elif kind == "block-gap":
            entry = int(fields[0])
            require(not entry or entry in tokens, "origem de bloco pendente")
            block_gaps.append(entry)
        elif kind == "capture-end":
            entry = int(fields[0])
            require(entry in open_captures, "fim de captura incompatível")
            open_captures.remove(entry)
        elif kind == "bind":
            expression, target, slot = map(int, fields[:3])
            frame, capture, scope = map(int, fields[5:])
            _, token = expressions[expression]
            require(expression in live and target in open_vars and frame in open_owners and
                    fields[3] in ("R", "W", "A", "I", "U", "M") and
                    fields[4] in ("R", "W", "A", "M", "Q"), "vínculo pendente ou incompatível")
            owner, _, declared_slot, category = variables[target]
            if scope == constant("HB_VS_CBLOCAL_VAR"):
                require(capture in open_captures and captures[capture]["target"] == target and
                        captures[capture]["slot"] == slot and ancestor(captures[capture]["holder"], frame), "seletor de captura incompatível")
            elif scope == constant("HB_VS_LOCAL_VAR"):
                require(not capture and (owner, declared_slot) == (frame, slot) and
                        category in ("PARAMETER", "LOCAL", "BLOCK_PARAMETER"), "slot local incompatível")
            else:
                require(not capture and scope in (constant("HB_VS_STATIC_VAR"), constant("HB_VS_GLOBAL_STATIC")) and slot > 0 and
                        category in ("FUNCTION_STATIC", "MODULE_STATIC"), "seletor STATIC incompatível")
            bound.setdefault(expression, []).append(dict(target=target, role=fields[3], emitted=fields[4],
                                                          owner=frame, slot=slot))
            references.append((target, token, fields[3], fields[4], frame, capture))
            pursued.add(expression)
            if expression in rewrites:
                require(fields[3] in ("W", "I"), "reescrita sem papel de destino")
                read = rewrites[expression]
                references.append((target, expressions[read][1], "R", "redução", frame, capture))
                pursued.add(read)
        elif kind == "symbol":
            entry = new(fields[0])
            symbols[entry] = dict(name=text(fields[1]), closed=False)
        elif kind == "table-slot":
            entry, slot, deferred, local = map(int, fields)
            symbol = symbols[entry]
            require(not symbol["closed"] and "slot" not in symbol and slot >= 0 and
                    slot not in table_slots and deferred in (0, 1) and local in (0, 1), "slot de tabela incompatível")
            table_slots.add(slot)
            symbol.update(slot=slot, deferred=bool(deferred), local=bool(local))
        elif kind == "message":
            owner, slot, explicit = map(int, fields[:3])
            name = text(fields[3])
            token = int(fields[4])
            require(owner in open_owners and 0 <= slot <= 65535 and explicit in (0, 1) and
                    (bool(name) or slot == 65535) and (not token or token in tokens) and
                    fields[5:] == ["0", ""], "seleção de mensagem incompatível")
            messages.append(dict(owner=owner, slot=slot if name else None, name=name or None,
                                 explicit_receiver=bool(explicit), dynamic_target=None,
                                 token=token, reference=None, argument=None))
        elif kind == "message-receiver":
            require(version >= 5 and messages and "receiver" not in messages[-1] and
                    fields[0] in ("implicit", "self", "call-result", "expression"),
                    "receptor incompatível")
            messages[-1]["receiver"] = dict(kind=fields[0], name=text(fields[1]) or None)
        elif kind == "symbol-end":
            entry, target, has_native = map(int, fields)
            symbol = symbols[entry]
            require(not symbol["closed"] and has_native in (0, 1) and
                    (not target or (has_native and target in open_owners and
                     owners[target]["category"] in ("FUNCTION", "PROCEDURE"))),
                    "associação de símbolo incompatível")
            if symbol.get("local"):
                require(symbol.get("table_owner") == (target or None), "destino divergente na tabela")
            symbol.update(target=target or None, has_native=bool(has_native), closed=True)
        elif kind == "invoke":
            expression, symbol, frame = map(int, fields[:3])
            require(expression in live and symbol in symbols and not symbols[symbol]["closed"] and
                    frame in open_owners and fields[3] in ("C", "F"), "chamada pendente ou incompatível")
            offset = int(fields[4]) if version >= 6 else None
            require(offset is None or offset >= 0, "posição P-code incompatível")
            emission_key = (expression, symbol, frame, offset)
            if fields[3] == "C" and offset is not None:
                require(emission_key not in emission_sites, "emissão P-code repetida")
                emission_sites.add(emission_key)
                current_call = emission_key
            selected.setdefault(expression, []).append(dict(symbol=symbol, name=symbols[symbol]["name"],
                                                             owner=frame, role=fields[3], offset=offset))
            calls.append((expressions[expression][1], frame, symbol, fields[3], offset, emission_key))
            pursued.add(expression)
        elif kind == "call-argument":
            ordinal, role, site = fields
            ordinal, site = int(ordinal), int(site)
            require(version >= 8 and current_call is not None and ordinal > 0 and
                    role in (("function_ref", "codeblock", "omitted", "nil", "reference", "variadic", "expression")
                             if version >= 9 else ("function_ref", "codeblock")) and (not site or site in tokens),
                    "argumento de chamada incompatível")
            seen = arguments.setdefault(current_call, [])
            require(not seen or ordinal > seen[-1]["ordinal"], "argumento repetido ou fora de ordem")
            seen.append(dict(ordinal=ordinal, role=role, token=site))
        elif kind == "pcode-final":
            key = tuple(map(int, fields[:4]))
            final = int(fields[4])
            require(version >= 6 and key in emission_sites and key not in final_positions and final >= 0,
                    "posição P-code final sem emissão correspondente")
            final_positions[key] = final
            if version >= 7:
                block_base = int(fields[5])
                require(0 <= block_base <= final, "base P-code de bloco incompatível")
                if block_base:
                    block_positions[key] = dict(base=block_base, offset=final - block_base)
        elif kind == "value-frame":
            owner, formals, variadic, positional_locals = map(int, fields)
            require(owner in owners and owner not in value_frames and 0 <= formals <= 255 and
                    variadic in (0, 1) and positional_locals in (0, 1), "frame de valores inválido")
            value_frames[owner] = dict(formals=formals, variadic=bool(variadic), positional_locals=bool(positional_locals),
                                       locals=[], instructions=[])
        elif kind == "value-local":
            owner, slot = map(int, fields[:2])
            names = value_frames[owner]["locals"]
            require(slot == len(names) + 1, "slot local fora de ordem")
            names.append(text(fields[2]))
        elif kind == "instruction":
            owner, offset, end, opcode = map(int, fields[:4])
            instructions = value_frames[owner]["instructions"]
            require(offset == (instructions[-1][1] if instructions else 0) and offset < end and
                    0 <= opcode < 256, "posição de instrução inválida")
            instructions.append([offset, end, opcode])
        elif kind == "emit":
            emissions.append(list(map(int, fields)))
        elif kind == "result":
            reports.append(list(map(int, fields)))

    if preview:
        require(counters["coverage"] == 1 and proof["lexeme"] and proof["lexeme"][-1][0] == 0,
                "cobertura do frontend ausente ou incompleta")
        require(not counters["pp-step"], "expansão do PP com origem composta ou substituição")
        require(expansions.keys() == proof["outputs"].keys(),
                "expansão do PP sem prova de saída numérica independente")
        require(counters["pp-capture-count"] == len(expansions) and
                counters["pp-preview"] == 2 * len(expansions), "prévia de expansão do PP incompleta")
        for event, (literal, value) in proof["outputs"].items():
            firing = expansions[event]
            rule = rules[firing["rule"]]
            require(rule["category"] == "define" and rule["action"] == "install" and
                    rule["origin"] and firing["origin"], "expansão do PP sem regra ou gatilho físico")
            match, result = previews[event]
            require(match.get("capture_total") == 0 and not match["truncated"] and
                    not result["truncated"] and result["text"].encode() == value and
                    origin_graph[literal]["bytes"] == value.hex() and
                    origin_graph[firing["origin"]]["bytes"] == match["text"].encode().hex(),
                    "expansão do PP sem correspondência física exata")
        require(not any(row[3] for row in proof["lexeme"]), "macro no fluxo léxico")
        require(not counters["discard-iif"], "IIf descartado antes do vínculo")
        ids_lexed = [site for _, site, identifier, _ in proof["lexeme"] if identifier]
        ids_reduced = [site for site, in proof["obligation"]]
        require(ids_lexed == ids_reduced and len(set(ids_lexed)) == len(ids_lexed)
                and all(site in tokens for site in ids_lexed),
                "IdentName sem identificador físico único ou divergência lexer/parser")

    require(relation_seal == sum(counters[k] for k in relation_events), "selo de relações inválido")
    require(counters["transitions"] == 1, "selo de expressões ausente")
    require(not (live or open_owners or open_vars or open_captures or active_rules or
                 any(not sym["closed"] for sym in symbols.values())) and all(doc["closed"] for doc in documents.values()), "IDs pendentes no encerramento")
    require(status == 0 and reports == [[0, 0]], "compilação inválida")
    mode = recipe["mode"]
    require(initial_modes == [mode], "modalidade C solicitada difere da configuração inicial")
    for transition in mode_changes:
        require(transition["previous"] == mode, "transição de modalidade C incompatível")
        mode = transition["effective"]
    require(emissions == [[0, mode]], "modalidade de emissão sem transição comprovada")
    require(len(configs) == 1 and configs[0][:3] == recipe.get("effective_config", [1, 1, 0]), "opções efetivas incompatíveis")
    require([os.path.normpath(path) for path in include_paths] == recipe["includes"],
            "ordem efetiva de includes incompatível")
    require(defines == [(item + ("=" if "=" not in item else "")).split("=", 1)
                        for item in recipe["defines"]] +
            ([["HB_COMPAT_C53", "<undef>"]] if recipe.get("without_c53") else []),
            "defines efetivos incompatíveis")
    require(modules == [recipe["unit"]], "fora do recorte de um módulo PRG")
    require(any(doc["path"] == modules[0] for doc in documents.values()), "PRG sem abertura observada")

    for node in origin_graph.values():
        if node["kind"] == "physical":
            doc = documents[node.pop("source")]
            begin = node.pop("offset")
            raw_bytes = bytes.fromhex(node["bytes"])
            end = begin + len(raw_bytes)
            require(doc["data"][begin:end] == raw_bytes, "bytes da origem incompatíveis com a revisão")
            line = bisect_right(doc["lines"], begin - 1)
            node.update(file=doc["path"], line=line, column=begin - doc["lines"][line - 1],
                        interval=[begin, end])

    def location(token):
        file_id, begin, origin, name, _ = tokens[token]
        if not file_id:
            return None
        doc = documents[file_id]
        end = begin + len(origin)
        require(doc["data"][begin:end] == origin, "bytes da origem incompatíveis com a revisão")
        if spelling(origin) != spelling(name):
            return None
        line = bisect_right(doc["lines"], begin - 1)
        return dict(file=doc["path"], line=line, column=begin - doc["lines"][line - 1],
                    start=begin, end=end, name=spelling(name).decode("utf-8"))

    def point_key(point):
        return point["file"], point["start"], point["end"]

    gaps = Counter()
    positions = {}
    incomplete = []
    roots = set()

    def indirect(kind, token, **fact):
        if not token:
            return
        _, _, _, name, lineage = tokens[token]
        if lineage:
            roots.add(lineage)
        incomplete.append(dict(kind=kind, name=name.decode("ascii", errors="backslashreplace"), origin=lineage or None, **fact))

    def gap(reason, point=None):
        gaps[reason] += 1
        if point:
            key = (*point_key(point), reason)
            positions[key] = dict(point, reason=reason)

    for token in block_gaps:
        gap("quadro nativo sem confirmação do proprietário lexical", location(token) if token else None)

    declarations, usage, initials = {}, {}, Counter()
    for identity, (owner, token, _, category) in variables.items():
        point = location(token)
        if point:
            declarations[identity] = dict(point, owner=owners[owner]["name"] or "{|…|}", owner_id=owner, identity=identity,
                                          category=category, initialization=None)
        else:
            gap("declaração sem origem física")
            indirect("declaração", token, target=identity, owner=owner, category=category)

    origins, closed = expression_rows(traces, expressions, bound, selected, messages,
                                      owners, tokens, location)
    if preview:
        proof["closed"] = closed
    for expression, (_, token) in expressions.items():
        if expression in structural:
            continue
        point = location(token)
        if not point:
            gap("expressão sem origem física")
        if expression in outside:
            gap("resolução fora do recorte", point)
        elif expression not in pursued and not (preview and expression in closed):
            gap("expressão sem resolução observada", point)

    at_point = {}
    for identity, point in declarations.items():
        at_point.setdefault(point_key(point), set()).add((identity, "declaração"))
    for target, token, role, emitted, owner, capture in references:
        point = location(token)
        if not point:
            indirect("uso", token, target=target, owner=owner, role="RW" if role == "M" else role,
                     native_event=emitted, capture=capture or None)
            continue
        if target not in declarations:
            gap("declaração alvo sem origem física", point)
            indirect("uso", token, target=target, owner=owner, role="RW" if role == "M" else role,
                     position=point, native_event=emitted, capture=capture or None)
            continue
        decl = declarations[target]
        require(point["name"] == decl["name"], "assinatura nativa incompatível")
        if role == "I":
            require(decl["category"] in ("LOCAL", "MODULE_STATIC", "FUNCTION_STATIC") and point_key(decl) == point_key(point),
                    "inicialização sem declaração correspondente")
            initials[target] += 1
            continue
        key = point_key(point)
        at_point.setdefault(key, set()).add((target, "uso"))
        entry = usage.setdefault((target, *key), dict(point, identity=target, owner_id=owner,
                                                        events=Counter(), native_events=Counter(), captures=set()))
        if entry["owner_id"] != owner:
            gap("proprietário ambíguo", point)
            at_point[key].add((owner, "proprietário divergente"))
        if capture:
            entry["captures"].add(capture)
        entry["events"][role] += 1
        entry["native_events"][emitted] += 1

    scopes = {}
    for identity, frame in owners.items():
        point = location(frame["token"]) if frame["token"] else None
        if point:
            at_point.setdefault(point_key(point), set()).add((identity, "escopo"))
        elif frame["category"] in ("FUNCTION", "PROCEDURE", "BLOCK"):
            gap("escopo sem origem física")
            indirect("escopo", frame["token"], target=identity, owner=frame["parent"],
                     category=frame["category"])
        scopes[identity] = dict(frame, identity=identity, position=point)

    def argument_location(token):
        if not token:
            return None
        name, origin = tokens[token][3:]
        while origin:
            node = origin_graph[origin]
            if node["kind"] == "physical":
                if spelling(bytes.fromhex(node["bytes"])) != spelling(name):
                    return None
                return dict(file=node["file"], line=node["line"], column=node["column"],
                            start=node["interval"][0], end=node["interval"][1])
            if node["kind"] not in ("argument", "define", "translate", "command"):
                break
            origin = node["inputs"][0]
        return None

    invocations, pp_calls, call_sites = {}, [], Counter()
    call_points, call_emissions = [], []
    for token, frame, native_symbol, role, _, _ in calls:
        direct = location(token) if token else None
        point = direct or argument_location(token)
        if point:
            call_sites[point_key(point)] += 1
        call_points.append((direct, point))

    for (token, frame, native_symbol, role, offset, emission_key), (direct, point) in zip(calls, call_points, strict=True):
        symbol = symbols[native_symbol]
        target = symbol["target"]
        role = "call" if role == "C" else "function_ref"
        origin = tokens[token][-1] if token else 0
        if offset is not None:
            if origin:
                roots.add(origin)
            for arg in arguments.get(emission_key, ()):
                if arg["token"] and tokens[arg["token"]][-1]:
                    roots.add(tokens[arg["token"]][-1])
            call_emissions.append(dict(site=point, symbol=native_symbol, owner=frame, role=role,
                                       origin=origin or None, buffer_offset=offset,
                                       **({"pp_ordinal": len(pp_calls)} if not direct and version >= 8 else {}),
                                       final_offset=final_positions.get(emission_key),
                                       **({"arguments": [
                                           dict(ordinal=arg["ordinal"], role=arg["role"],
                                                site=location(arg["token"]) if arg["token"] else None,
                                                origin=(tokens[arg["token"]][-1] or None) if arg["token"] else None)
                                           for arg in arguments[emission_key]
                                           if arg["role"] in ("function_ref", "codeblock")]}
                                          if emission_key in arguments else {}),
                                       **({"actuals": [
                                           dict(ordinal=arg["ordinal"], role=arg["role"],
                                                site=location(arg["token"]) if arg["token"] else None,
                                                origin=(tokens[arg["token"]][-1] or None) if arg["token"] else None)
                                           for arg in arguments[emission_key]]}
                                          if version >= 9 and emission_key in arguments else {}),
                                       **({"final_block": block_positions[emission_key]}
                                          if emission_key in block_positions else {})))
        for argument in arguments.get(emission_key, ()):
            if argument["token"] and tokens[argument["token"]][-1]:
                roots.add(tokens[argument["token"]][-1])
        if not direct:
            if origin:
                roots.add(origin)
            unique = point and call_sites[point_key(point)] == 1
            pp_calls.append(dict(kind=role, name=symbol["name"], owner=frame, target=target,
                                 symbol=native_symbol, origin=origin or None, site=point if unique else None,
                                 physical_site=point, physical_multiplicity=call_sites[point_key(point)] if point else None,
                                 position="captured" if unique else "multiple" if point else
                                 "composite" if origin else "unavailable"))
            if not unique:
                indirect(role, token, target=target, owner=frame, symbol=native_symbol)
                continue
        key = point_key(point)
        at_point.setdefault(key, set()).add((native_symbol, frame, role))
        entry = invocations.setdefault(key, dict(point, owner_id=frame, symbol=native_symbol,
                                                 target=target, kind=role, name=symbol["name"], events=0))
        entry["events"] += 1

    # These positions locate the native rewrite trigger. A trigger need
    # not have the same spelling, scope or meaning as any expansion result.
    for root in roots:
        queue, seen = [root], set()
        while queue:
            origin = queue.pop()
            if not origin or origin in seen:
                continue
            seen.add(origin)
            node = origin_graph[origin]
            if node["kind"] == "physical":
                continue
            left, right = node["inputs"]
            if node["kind"] in ("define", "translate", "command") and right:
                trigger = origin_graph[right]
                if trigger["kind"] == "physical":
                    start, end = trigger["interval"]
                    gap("origem expandida sem intervalo semântico único",
                        dict(file=trigger["file"], line=trigger["line"], column=trigger["column"],
                             start=start, end=end))
            queue.extend((left, right))

    ambiguous = {key for key, entries in at_point.items() if len(entries) > 1}
    conflicting = {key[:3] for key in positions if key[3] == "resolução fora do recorte"}
    for key in (conflicting & at_point.keys()) | ambiguous:
        ambiguous.add(key)
        file, start, end = key
        location_row = next(doc for doc in documents.values() if doc["path"] == file)
        line = bisect_right(location_row["lines"], start - 1)
        gap("origem ambígua", dict(file=file, start=start, end=end, line=line,
                                  column=start - location_row["lines"][line - 1]))

    for identity, entry in list(declarations.items()):
        if point_key(entry) in ambiguous:
            del declarations[identity]
        elif initials[identity]:
            entry["initialization"] = initials[identity]
    for key, entry in list(usage.items()):
        if point_key(entry) in ambiguous or entry["identity"] not in declarations:
            if point_key(entry) not in ambiguous:
                gap("declaração alvo ambígua", entry)
            del usage[key]
            continue
        roles = set(entry["events"])
        entry["access"] = ("RW" if "M" in roles and roles <= {"M", "R", "W"} else
                           "".join(sorted(roles)) if roles <= {"R", "W"} or roles == {"A"} else "U")
        entry["captures"] = sorted(entry["captures"])
        if entry["access"] == "U":
            gap("papel de acesso indeterminado")

    for frame in scopes.values():
        if frame["position"] and point_key(frame["position"]) in ambiguous:
            frame["position"] = None
        frame.pop("token")
    for key in ambiguous:
        invocations.pop(key, None)
    for call in pp_calls:
        if call["site"] and point_key(call["site"]) in ambiguous:
            call.update(site=None, position="multiple")
    retained_captures = [entry for entry in captures.values() if entry["target"] in declarations]

    dependencies = {}
    require(not ({doc["path"] for doc in documents.values()} & {miss["path"] for miss in misses}),
            "o mesmo caminho mudou de disponibilidade durante a coleta")
    for doc in documents.values():
        stored = dict(path=doc["path"], stamp=doc["stamp"], sha256=sha(doc["data"]))
        require(dependencies.setdefault(doc["path"], stored) == stored, "revisões misturadas em aberturas do PP")
    evidence = dict(counts=dict(counters), emissions=emissions, include_paths=include_paths,
                    defines=defines, config=configs[0], standard="regras padrão embutidas", attempts=misses,
                    gaps=dict(gaps), outside_scopes=dict(sum(outside.values(), Counter())))
    evidence["openings"] = openings
    evidence["emission_mode"] = dict(requested=recipe["mode"], initial=initial_modes[0],
                                     directives=mode_changes, observed=mode)
    evidence["transport"] = version
    if version >= 6:
        evidence["call_emissions"] = [fact for fact in call_emissions
                                      if fact["site"] and point_key(fact["site"]) in invocations]
    if version >= 8:
        evidence["graph_emissions"] = call_emissions
    if version >= 9:
        evidence["value_frames"] = value_frames
    if version >= 5:
        for (expr, scope, access, alias), count in dynamic_uses.items():
            owner, token = expressions[expr]
            dynamic.append(dict(owner=owner, token=token, scope=scope, access=access, events=count,
                                kind="resolution", alias=alias or None, name=text(tokens[token][3].hex())))
        grouped = {}
        for fact in dynamic:
            token = fact.pop("token")
            point = (location(token) or argument_location(token)) if token else None
            if point:
                point = dict(point, name=fact["name"])
            origin = tokens[token][-1] if token else 0
            if origin:
                roots.add(origin)
            row = dict(fact, site=point, origin=origin or None)
            count = row.pop("events", 1)
            # Keep operations without a common physical or PP origin separate.
            key = repr(fact | dict(site=point)) if point else repr(row) if origin else len(grouped)
            item = grouped.setdefault(key, dict(row, events=0, origins=[]))
            item["events"] += count
            if origin and origin not in item["origins"]:
                item["origins"].append(origin)
        for item in grouped.values():
            if len(item["origins"]) > 1:
                item["origin"] = None
        evidence["dynamic_variables"] = list(grouped.values())
    evidence["symbols"] = symbols
    for message in messages:
        token = message.pop("token")
        message["site"] = location(token) if token else None
        message["origin"] = (tokens[token][-1] or None) if token else None
        if message["origin"]:
            roots.add(message["origin"])
    for ret in returns:
        ret["site"] = location(ret["keyword"])
        ret["origin"] = tokens[ret["keyword"]][-1] or None
        if ret["origin"]:
            roots.add(ret["origin"])
    for emission, items in arguments.items():
        expr = emission[0]
        if len(dispatch.get(expr, [])) == 1:
            dispatch[expr][0]["arguments"] = items
    routine_origins = {k: tokens[v["token"]][-1] for k, v in owners.items() if v["token"]}
    roots.update(o for o in routine_origins.values() if o)
    roots.update(m["origin"] for m in members if m["origin"])
    roots.update(o for group in matches.values() for o in group)
    evidence["relations"] = dict(sends=sends, members=members, matches=matches, routine_origins=routine_origins,
                                 inputs=inputs, edges=edges, returns=returns, formals=formal_ids, dispatch=dispatch,
                                 scopes=scopes, declarations=declarations,
                                 frames={k: {field: row[field] for field in
                                         ("formals", "variadic", "positional_locals")}
                                         for k, row in value_frames.items()})
    evidence["expression_origins"] = origins
    evidence["expression_session"] = run
    roots.update(row["origin"] for row in origins.values() if row["origin"])
    evidence["messages"] = messages
    evidence["incomplete_origins"] = incomplete
    evidence["rule_timeline"] = timeline
    evidence["pp_calls"] = pp_calls
    evidence["pp_previews"] = previews
    roots.update(event["origin"] for event in timeline if event["origin"])
    needed = {}
    while roots:
        node = roots.pop()
        if node not in needed:
            needed[node] = origin_graph[node]
            roots.update(child for child in needed[node].get("inputs", []) if child)
    for fact in declared_types.values():
        first, last = fact.pop("first"), fact.pop("last")
        if first:
            fact["endpoints"] = [
                dict(location=location(token), expanded=tokens[token][3].decode("utf-8"),
                     origin=tokens[token][4] or None)
                for token in (first, last)
            ]
            # Preserve lineage even when a type token has no direct physical site.
            pending = [point["origin"] for point in fact["endpoints"] if point["origin"]]
            while pending:
                node = pending.pop()
                if node not in needed:
                    needed[node] = origin_graph[node]
                    pending.extend(item for item in needed[node].get("inputs", []) if item)
    evidence["declared_types"] = {identity: fact for identity, fact in declared_types.items()
                                  if identity in declarations}
    evidence["origin_graph"] = needed
    if preview:
        proof.update(tokens=tokens, expressions=expressions, origins=origin_graph,
                     variables=variables, files={i: doc["path"] for i, doc in documents.items()})
    return dict(**({"proof": proof} if preview else {}),
                declarations=declarations, references=list(usage.values()),
                dependencies=list(dependencies.values()), evidence=evidence, gaps=list(positions.values()),
                scopes=list(scopes.values()), invocations=list(invocations.values()),
                captures=retained_captures)
