"""Join a closed, explicitly trusted ST fixture trace. Never resolve a message here."""
from transport import require


def paths(events):
    link = None
    classes, registrations, blocks = {}, {}, {}
    site = capture = passed = evaluated = None
    stack, rows = [], []
    for seq, event in enumerate(events, 0):
        kind, *fields = event
        if kind == "link":
            link, = fields
            require(seq == 0, "unexpected build record")
        elif kind == "class":
            handle, name = fields
            require(handle not in classes, "duplicate class")
            classes[handle] = name
        elif kind == "register":
            handle, selector, symbol = fields
            require(handle in classes and handle not in registrations and selector.upper() == "RESULT",
                    "unexpected registration")
            registrations[handle] = symbol
        elif kind == "create":
            block, obj = fields
            require(block not in blocks, "block reused")
            blocks[block] = dict(block=block, receiver=obj, creation=seq)
        elif kind == "store":
            obj, block = fields
            require(blocks[block]["receiver"] == obj, "storage mismatch")
            blocks[block]["storage"] = seq
        elif kind == "pass":
            require(passed is None, "overlapping callbacks")
            passed, = fields
        elif kind == "eval":
            block, slots = fields
            require(passed == block and evaluated is None, "different block invoked")
            evaluated = dict(blocks[block], invocation=seq, slots=slots)
        elif kind == "capture":
            block, obj, value = fields
            require(evaluated and passed == block and evaluated["receiver"] == obj, "capture mismatch")
            capture = dict(evaluated, count=value)
            passed = evaluated = None
        elif kind == "site":
            require(site is None, "site without send")
            site = dict(frame=fields[0], offset=fields[1])
        elif kind == "select":
            obj, cls, selector, lookup, slot, provider, handle, symbol, frame_class, line = fields
            require(selector == "RESULT" and classes[handle] == provider and classes[lookup] == frame_class
                    and registrations[handle] == symbol, "selection outside registration")
            require(bool(line) == bool(site), "missing or extra send site")
            require(not capture or obj == capture["receiver"], "receiver mismatch")
            stack.append(dict(sequence=seq, receiver=obj, receiver_class=cls, selector=selector,
                              lookup_class=frame_class, lookup_handle=lookup, method_slot=slot,
                              provider=provider, provider_handle=handle, selected=symbol,
                              site=site, line=line, capture=capture, parent=stack[-1]["sequence"] if stack else None))
            if symbol == "EXTERNALRESULT":
                require(link and link["symbol"] == "HB_FUN_EXTERNALRESULT", "missing external definition")
                stack[-1]["build_selection"] = link
            site = capture = None
        elif kind == "enter":
            require(stack and stack[-1]["receiver"] == fields[0], "wrong entry")
            stack[-1]["entry_line"] = fields[2]
        elif kind == "body":
            require(stack, "unpaired body")
            row = stack.pop()
            obj, body, frame, line, value, returned = fields
            require(row["provider"] == body.upper() and row["receiver"] == obj, "body mismatch")
            rows.append(dict(row, body=body, frame=frame, body_line=line, input=value, returned=returned,
                             completion=seq))
        elif kind in ("via", "literal", "computed", "nested", "loop", "split"):
            require(rows and not stack and rows[-1]["returned"] == fields[0], "return mismatch")
            rows[-1]["consumer"] = kind
            if kind == "via":
                require(rows[-1]["capture"] and fields[0] == fields[1], "caller effect mismatch")
                rows[-1]["caller_write"] = dict(variable="N", value=fields[1], event=seq)
        elif kind == "sum":
            require(len(rows) == 2 and sum(r["returned"] for r in rows) == fields[0], "sum mismatch")
            for row in rows:
                row.update(consumer="sum", sum=fields[0])
        elif kind != "unknown":
            raise ValueError("unsupported event")
    require(link and rows and not (stack or site or evaluated or passed or capture), "incomplete session")
    return sorted(rows, key=lambda row: row["sequence"])


def validate(doc, binding):
    scope = doc["scope"]
    require(scope["version"] == 1 and scope["binding"] == binding, "different snapshot or profile")
    require(scope["kind"] in ("vm", "hrb", "elf") and scope["thread"] == "ST",
            "unsupported evidence or concurrent trace")
    require(len(scope["session"]) == 32 and len(scope["artifact"]) == 64, "missing session or artifact")
    require(doc["count"] == len(doc["events"]) > 0, "incomplete evidence")
    for seq, record in enumerate(doc["events"], 1):
        require(record["scope"] == scope and record["seq"] == seq, "foreign or reordered event")
    return [record["data"] for record in doc["events"]]


def load(spec, binding):
    from hashlib import sha256
    import json
    from pathlib import Path

    pin, file = spec.split("@", 1)
    path = Path(file)
    require(path.is_file() and path.stat().st_size <= 4194304, "expected a small evidence file")
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == pin, "evidence digest mismatch")
    doc = json.loads(raw)
    return doc["scope"], validate(doc, binding)


def query(db, ns, members, args, answer):
    import json
    import project
    from queries import provenance_rows
    from time import perf_counter

    started = perf_counter()
    name = args.name.upper()
    snapshot = answer["snapshot"]
    binding = project.digest([ns, answer["project"], answer["profile"], snapshot,
                              [(m["unit"], m["generation"], m["profile"]) for m in members]])
    entry = dict(name=name, binding=binding, evidence=args.evidence and args.evidence.split("@")[0])
    rows, candidates, calls = [], [], []
    for generation, data in provenance_rows(db, members):
        for candidate in project.class_rows(db, data, generation, ns, name, None, args.details):
            if (candidate["name"] or "").upper() == name:
                candidates.append(candidate)
        for ordinal, msg in enumerate(data["messages"]):
            if msg["name"] == name:
                calls.append(dict(id=project.token(ns, generation, f"m{ordinal}"), site=msg["site"],
                                  caller=project.token(ns, generation, f"s{msg['owner']}"),
                                  receiver=msg.get("receiver"), origin=msg["origin"]))
    dynamic = list(project.relation_rows(db, snapshot, ns, "uses", "__OBJSENDMSG", None, None, False, None))
    built = perf_counter()
    rows.extend(dict(kind="candidate", evidence=c, first_missing="runtime_selection") for c in candidates)
    rows.extend(dict(kind="occurrence", evidence=c, first_missing="receiver_instance") for c in calls)
    rows.extend(dict(kind="dynamic", evidence=c, first_missing="selector", relevance="unknown") for c in dynamic)
    if args.evidence:
        try:
            scope, events = load(args.evidence, binding)
            from pathlib import Path
            inputs = scope["inputs"]
            expected = {str(Path(answer["project"]) / file): revision for file, revision in inputs.items()}
            indexed = {(row[0], row[1]) for row in db.execute(
                "SELECT d.file,d.revision FROM dependency d JOIN project_member m "
                "ON d.generation=m.generation WHERE m.snapshot=?", (snapshot,))}
            require(not answer["summary"]["refused"] and expected.items() <= indexed
                    and all(m["unit"] in expected for m in members) and expected,
                    "evidence sources differ from snapshot")
            entry.update(scope=scope, trust="explicit_fixture_coordinator")
            if scope["kind"] == "vm":
                require(name == "RESULT", "trace covers Result only")
                for event in paths(events):
                    if event.get("build_selection"):
                        require(event["build_selection"]["artifact"] == scope["artifact"], "different product")
                    sites = [c["id"] for c in calls if c["site"] and c["site"]["line"] == event["line"]]
                    declarations = [c["id"] for c in candidates if
                                    (c["class_name"] or "").upper() == event["provider"]]
                    rows.append(dict(kind="observed", evidence=event, occurrence_candidates=sites,
                                     declaration_candidates=declarations,
                                     first_missing="source_to_product_occurrence"))
            elif scope["kind"] == "elf":
                require(name == "MAIN" and len(events) == 2 and events[0]["build"] == events[1]["build"]
                        and events[0]["provider"] == events[1]["object"]
                        and [e["symbol"] for e in events] == ["HB_FUN_MYFUNC", "HB_FUN_MYFUNC1"]
                        and all(e["product"] == scope["artifact"] and e["state"] == "build_selected"
                                for e in events), "incompatible ELF witness")
                rows.extend(dict(kind="build_selected", evidence=e, first_missing="vm_execution")
                            for e in events)
            else:
                require(name in ("COLLISIONTEN", "EXISTINGTEN"), "unsupported HRB name")
                rows.extend(dict(kind="lifecycle", sequence=i, evidence=e,
                                 first_missing="general_module_resolution")
                            for i, e in enumerate(events, 1) if e[0] in ("modules", "load", "config")
                            or len(e) == 5 and e[1] == name or len(e) == 2)
        except (TypeError, IndexError, KeyError, AttributeError) as exc:
            raise ValueError("invalid evidence") from exc
    composed = perf_counter()
    page = rows[args.offset:args.offset + args.limit]
    end = args.offset + len(page)
    gaps = sorted({r["first_missing"] for r in rows} | {"incomplete_dynamic_coverage"})
    filtered = perf_counter()
    size = len(json.dumps(page, separators=(",", ":"), ensure_ascii=False).encode())
    times = [started, built, composed, filtered, perf_counter()]
    return dict(answer, entry=entry, rows=page, gaps=gaps, gaps_observed=len(gaps), observed=len(rows),
                truncated=end < len(rows), next_offset=end if end < len(rows) else None,
                row_bytes=size, ms=dict(zip(("construction", "composition", "page", "serialization"),
                [round((b-a)*1000, 4) for a, b in zip(times, times[1:])])))
