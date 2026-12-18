"""Build an AST from the official Harbour parser's shift/reduce stream."""
import os

SKIP = {"Crlf", "CrlfStmnt", "Line", "BlockEnd", "EndIf", "EndSeqID"}
PUNCT = {"'('", "')'", "'{'", "'}'", "','", "':'", "'['", "']'", "'|'", "CBSTART"}
LISTS = {"Source", "ArgList", "ParamList", "VarList", "ExtVarList", "BlockExpList",
         "BlockVarList", "ExpList", "ElemList", "IndexList", "Statements", "ForList", "ForArgs"}
BINARY = {"ExprMath", "ExprBool", "ExprRelation", "ExprEqual", "ExprAssign",
          "ExprPlusEq", "ExprMinusEq", "ExprMultEq", "ExprDivEq", "ExprModEq", "ExprExpEq"}
WRAPPERS = {"ExecFlow", "ForVar", "ForExpr", "LineStat", "EmptyStats", "SimpleExpression", "Expression", "ExtExpression", "EmptyExpression",
            "LeftExpression", "Argument", "ExtArgument", "ExprOperEq", "LValue",
            "LiteralValue", "NumValue", "Logical", "DateValue", "TimeStampValue",
            "NilValue", "SelfValue", "IdentName", "MacroAny", "SendId", "AliasId",
            "ExtVarDef", "BlockVars", "Params", "PostOp", "ArrayIndex"}
OPERATORS = {"INASSIGN": ":=", "PLUSEQ": "+=", "MINUSEQ": "-=", "MULTEQ": "*=",
             "DIVEQ": "/=", "MODEQ": "%=", "EXPEQ": "^=", "INC": "++", "DEC": "--",
             "LE": "<=", "GE": ">=", "EQ": "==", "POWER": "^"}
KINDS = {"NUM_LONG": "Integer", "NUM_DOUBLE": "Double", "LITERAL": "String",
         "IDENTIFIER": "Identifier", "MACROVAR": "MacroVariable", "MACROTEXT": "MacroText",
         "TRUEVALUE": "True", "FALSEVALUE": "False", "NIL": "Nil"}


def leaf(symbol, key, payload, project, locate):
    if symbol in PUNCT:
        return None
    token = {"kind": KINDS.get(symbol, symbol.strip("'"))}
    if symbol in ("IDENTIFIER", "DOIDENT", "MACROVAR", "MACROTEXT", "LITERAL"):
        raw = bytes.fromhex(payload.decode("ascii"))
        try:
            token["value"] = raw.decode("utf-8")
        except UnicodeDecodeError:
            token["bytesHex"] = raw.hex()
        if key != b"0":
            quoted = key.startswith(b"q")
            span = locate(key[1:] if quoted else key, raw.upper())
            if span:
                path, start, end = span
                role = "stringifiedFrom" if symbol == "LITERAL" and not quoted else "source"
                token[role] = dict(file=os.path.relpath(path, project), start=start, end=end)
    elif symbol in ("AS_DATE", "AS_VARIANT"):
        if payload:
            token["spelling"] = bytes.fromhex(payload.decode()).decode("ascii")
        if symbol == "AS_VARIANT" and key != b"0":
            token["typeOrigin"] = key.decode("ascii")
    elif symbol == "RETURN" and key != b"0":
        span = locate(key, b"RETURN")
        if span:
            path, start, end = span
            token["source"] = dict(file=os.path.relpath(path, project), start=start, end=end)
    elif symbol in ("FUNCTION", "PROCEDURE"):
        token["scopeFlags"] = int(payload)
    elif payload:
        token["value"] = payload.decode("ascii")
    return token


def node(kind, items):
    return dict(kind=kind, children=items)


def reduce_node(symbol, rhs, foreach=None):
    if foreach is not None or symbol == "ForEach":
        if symbol != "ForEach" or foreach is None:
            raise ValueError("missing or misplaced native FOR EACH record")
        variables, collections, direction, body = foreach
        slots = {variables, collections, body}
        if (direction not in (-1, 1) or len(slots) != 3 or min(slots) < 0 or
                max(slots) >= len(rhs) or any(not rhs[i] for i in slots)):
            raise ValueError("invalid native FOR EACH record")
        loop = rhs[body]
        if (rhs[variables]["kind"] != "ForList" or rhs[collections]["kind"] != "ForArgs" or
                loop["kind"] != "LoopBody"):
            raise ValueError("inconsistent native FOR EACH roles")
        return dict(kind="ForEach", variables=rhs[variables]["children"],
                    collections=rhs[collections]["children"], descending=direction < 0,
                    body=loop["body"], end=loop["end"])
    if symbol.startswith(("@", "$@")) or symbol in SKIP:
        return None
    parts = [item for item in rhs if item is not None]
    if symbol == "Main":
        units, current = [], None
        for item in parts[0]["children"] if parts else []:
            if item["kind"] == "Routine":
                current = item
                units.append(item)
            elif current is None:
                units.append(item)
            else:
                current["body"].append(item)
        return node("Module", units)
    if symbol in LISTS:
        if parts and parts[0]["kind"] == symbol:
            parts[0]["children"].extend(parts[1:])
            return parts[0]
        return node(symbol, parts)
    if symbol == "PareExpList" and parts and parts[0]["kind"] == "NominalMark":
        return dict(parts[0], kind="Nominal", children=parts[1]["children"])
    if symbol == "HashList":
        pairs = parts[0]["children"] if len(parts) == 4 else []
        pairs.append(dict(kind="Pair", key=parts[-3], value=parts[-1]))
        return node(symbol, pairs)
    if symbol == "Array":
        values = parts[0]["children"] if parts else []
        return node("Array", [] if values == [{"kind": "Missing"}] else values)
    if symbol == "Hash":
        return node("Hash", parts[0]["children"] if parts[0]["kind"] == "HashList" else [])
    if symbol == "ForStatements":
        return dict(kind="LoopBody", body=rhs[0]["children"] if rhs[0] else [],
                    end=rhs[-1])
    if symbol == "BlockHead":
        return node("BlockParameters", parts)
    if not parts:
        return {"kind": "Missing"} if symbol == "EmptyExpression" else None
    if symbol == "Function":
        return dict(kind="Routine", form=parts[0]["kind"], scopeFlags=parts[0]["scopeFlags"],
                    name=parts[1], parameters=parts[2:], body=[])
    if symbol == "BeginSeq":
        return dict(kind="Sequence", handler=rhs[2], body=rhs[4]["children"] if rhs[4] else [],
                    recover=rhs[6], always=rhs[8])
    if symbol in ("RecoverSeq", "AlwaysSeq"):
        record = dict(kind="Recover" if symbol == "RecoverSeq" else "Always",
                      body=rhs[-1]["children"] if rhs[-1] else [])
        if parts[0]["kind"] == "RecoverUsing":
            record["target"] = parts[0]["children"][-1]
        return record
    if symbol in ("IfBegin", "IfElseIf", "IfElse"):
        branches = parts[0]["children"] if parts[0]["kind"] == "Branches" else []
        test = next((p for p in parts if p["kind"] == "ExpList"), None)
        if test and len(test["children"]) == 1:
            test = test["children"][0]
        branches.append(dict(kind="Branch", condition=test,
                             body=rhs[-1]["children"] if rhs[-1] else []))
        return node("Branches", branches)
    if symbol == "IfEndif":
        return dict(kind="If", branches=[b for group in parts for b in group["children"]])
    if symbol == "Statement":
        if parts[0]["kind"] == "BREAK":
            return node("Break", parts[1:])

        if parts[0]["kind"] == "RETURN":
            result = node("Return", parts[1:])
            if "source" in parts[0]:
                result["source"] = parts[0]["source"]
            return result
        if len(parts) == 1:
            return parts[0]
    if symbol in WRAPPERS and len(parts) == 1:
        return parts[0]
    if symbol in BINARY and len(parts) == 3:
        op = parts[1]["kind"]
        kind = "Binary" if symbol in {"ExprMath", "ExprBool", "ExprRelation"} else "Assignment"
        return dict(kind=kind, operator=OPERATORS.get(op, op), left=parts[0], right=parts[2])
    if symbol in ("ExprPreOp", "ExprPostOp", "ExprUnary") and len(parts) == 2:
        postfix = symbol == "ExprPostOp"
        op = parts[int(postfix)]["kind"]
        return dict(kind="Unary", operator=OPERATORS.get(op, op),
                    postfix=postfix, operand=parts[int(not postfix)])
    if symbol == "Variable":
        return dict(kind="Variable", name=parts[0])
    if symbol == "VarDef":
        return dict(kind="Declaration", name=parts[0],
                    initializer=parts[-1] if any(t["kind"] == "INASSIGN" for t in parts) else None,
                    types=[t for t in parts[1:] if t["kind"] == "AsType"])
    if symbol in ("FunIdentCall", "FunCall", "ObjectMethod"):
        if len(parts) == 1:
            return parts[0]
        args = parts[1]["children"]
        if len(args) == 1 and args[0]["kind"] == "Missing":
            args = []
        return dict(kind="MethodCall" if symbol == "ObjectMethod" else "Call",
                    callee=parts[0], arguments=args)
    if symbol == "ObjectData":
        return dict(kind="Message", receiver=parts[0] if len(parts) > 1 else None,
                    selector=parts[-1])
    if symbol == "CodeBlock":
        return dict(kind="CodeBlock", parameters=parts[0]["children"],
                    body=parts[1]["children"] if len(parts) == 2 and
                    parts[1]["kind"] == "BlockExpList" else parts[1:])
    if symbol in ("AliasVar", "AliasExpr"):
        return dict(kind=symbol, alias=parts[0], target=parts[-1])
    if symbol.endswith("Alias") and parts[-1]["kind"] == "ALIASOP" and len(parts) == 2:
        return parts[0]
    if symbol == "MacroVar":
        return parts[0]
    if symbol == "RefArgument":
        return dict(kind="ByReference", target=parts[-1])
    # Preserve unsupported productions rather than guessing their meaning.
    return node(symbol, parts)


def fragments(joins, key, raw, project, locate):
    # Walk the concatenation tree iteratively, preserving left-to-right order.
    result = []
    pending = [(key, b"0", len(raw))]
    pos = 0
    while pending:
        child, src, size = pending.pop()
        if child != b"0":
            left, right = joins[child]
            if left[2] + right[2] != size:
                return []  # e.g. truncated identifier
            pending.extend((right, left))
            continue
        value = raw[pos:pos + size]
        part = dict(offset=pos, length=size, text=value.decode("utf-8", "replace"))
        span = locate(src, value.upper())
        if span:
            path, start, end = span
            part["source"] = dict(file=os.path.relpath(path, project), start=start, end=end)
        result.append(part)
        pos += size
    return result


def parse(trace, project, locate):
    joins = {}
    nominal = {}
    declared_types = set()
    stack = []
    accepted = False
    foreach = None
    for row in trace.splitlines():
        if row.startswith(b"nom-decl\t"):
            declared_types.add(row.split(b"\t")[1])
        elif row.startswith(b"nom-use\t"):
            _, key, kind, decl = row.split(b"\t")
            if kind == b"base" or decl in declared_types:
                nominal[key] = kind.decode(), decl.decode()
        elif row.startswith(b"join\t"):
            _, key, a, src_a, size_a, b, src_b, size_b = row.split(b"\t")
            joins[key] = ((a, src_a, int(size_a)), (b, src_b, int(size_b)))
        elif row.startswith((b"shift\t", b"identifier\t")):
            if row.startswith(b"identifier\t"):
                # IdentName reduced a keyword. Replace its syntactic token.
                stack.pop()
            _, symbol, key, payload = row.split(b"\t")
            if key in nominal and symbol in (b"AS_NUMERIC", b"'('"):
                kind, decl = nominal[key]
                stack.append(dict(kind="AS_NUMERIC" if symbol == b"AS_NUMERIC" else "NominalMark",
                                  nominal=kind, declaration=decl, occurrence=key.decode()))
            elif key.startswith(b"j"):
                token = leaf(symbol.decode(), b"0", payload, project, locate)
                token["fragments"] = fragments(joins, key[1:], bytes.fromhex(payload.decode()), project, locate)
                stack.append(token)
            else:
                stack.append(leaf(symbol.decode(), key, payload, project, locate))
        elif row.startswith(b"ast-foreach\t"):
            if foreach is not None:
                raise ValueError("duplicate native FOR EACH record")
            foreach = tuple(map(int, row.split(b"\t")[1:]))
        elif row.startswith(b"reduce\t"):
            _, symbol, size = row.split(b"\t")
            n = int(size)
            if n > len(stack):
                raise ValueError("parser stack underflow")
            rhs = stack[-n:] if n else []
            if n:
                del stack[-n:]
            stack.append(reduce_node(symbol.decode(), rhs, foreach))
            foreach = None
        elif row == b"accepted":
            accepted = True
    if foreach is not None or not accepted or len(stack) != 2 or stack[-1] != {"kind": "$end"} or stack[0]["kind"] != "Module":
        raise ValueError("incomplete parser trace")
    return stack[0]


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item)
