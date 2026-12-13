"""Conservative dynamic dispatch hints for the test AST. Never execute source text."""
from functools import lru_cache
import re
import subprocess


def children(node):
    for item in node.values():
        for child in item if isinstance(item, list) else (item,):
            if isinstance(child, dict) and 'kind' in child:
                yield child


def name(node):
    if not node:
        return None
    if node.get("kind") == "Variable":
        node = node["name"]
    return node.get("value") if node.get("kind") in ("Identifier", "MacroVariable") else None


def expression(node):
    while node and node["kind"] in ("MacroExpr", "PareExpList", "ExpList"):
        group = node["children"]
        if node["kind"] == "MacroExpr":
            group = group[1:]
        if len(group) != 1:
            return None
        node = group[0]
    return node


def inspect_dispatch(tree, work):
    sites = []

    @lru_cache(maxsize=256)
    def compile_text(text):
        if not text or not text.isascii() or "\0" in text or len(text) > 32768:
            return {"status": "unresolved"}
        # The helper compiles the text with Harbour's macro compiler. A valid
        # block does not prove the existence or visibility of any function.
        (work / "input.txt").write_bytes(text.encode("ascii"))
        try:
            proc = subprocess.run([work / "checkmacro"], cwd=work, capture_output=True, timeout=5)
        except subprocess.TimeoutExpired:
            return {"status": "probe-failed"}
        if proc.returncode or proc.stdout.strip() != b"B":
            return {"status": "probe-failed" if proc.returncode else "invalid-expression"}
        symbols = []
        for row in proc.stderr.splitlines():
            kind, _, value = row.partition(b"\t")
            if kind in (b"function", b"message"):
                symbols.append(dict(kind=kind.decode(), name=value.decode("ascii", "replace")))
        return {"status": "compiled-candidates" if symbols else "compiled-indirect", "symbols": symbols}

    def text_value(node, env):
        if not node:
            return None
        if node["kind"] == "String":
            return node.get("value")
        if node["kind"] == "Binary" and node["operator"] == "+":
            a, b = (text_value(node[k], env) for k in ("left", "right"))
            if a is not None and b is not None and len(a) + len(b) <= 32768:
                return a + b
        if node["kind"] in ("Variable", "MacroVariable"):
            return env.get(name(node))
        return None

    def record(mode, token, detail, arg=None):
        # Keep the spelling of the input variable separate from the name
        # obtained by interpreting its value. Only the former has a span.
        operand = expression(token) if token["kind"].startswith("Macro") else arg
        site = dict(routine=routine, mode=mode, source=token.get("source") or (token.get("name") or {}).get("source"), **detail)
        if arg and arg.get("stringifiedFrom"):
            site["stringifiedFrom"] = arg["stringifiedFrom"]
        if operand and operand.get("kind") in ("MacroVariable", "Variable"):
            ref = operand if operand["kind"] == "MacroVariable" else operand["name"]
            site["inputVariable"] = dict(name=name(ref), source=ref.get("source"))
        sites.append(site)

    def by_name(mode, token, arg, env):
        value = text_value(arg, env)
        hint = {"status": "unresolved"}
        if value is not None:
            if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", value):
                hint = {"status": "name-candidate", "candidate": value.upper()}
            else:
                hint = {"status": "non-identifier"}
        record(mode, token, hint, arg)

    def visit(node, env, role=None):
        kind = node["kind"]
        if kind == "CodeBlock":
            # A block may outlive this frame. Names here are construction-time
            # hints only. Never assume a closure runs at its declaration.
            scoped = env.copy()
            for group in node["parameters"]:
                for param in group.get("children", []):
                    scoped.pop(name(param), None)
            for child in node["body"]:
                visit(child, scoped)
            return
        if kind in ("MacroVariable", "MacroExpr", "MacroText"):
            source = expression(node)
            if role:
                by_name(role, node, source, env)
            elif kind == "MacroText":
                record("composed-text", node, {"status": "runtime-dependent", "text": node.get("value")})
            elif kind == "MacroExpr":
                record("macro-expression", source or node, {"status": "deferred-or-immediate",
                       "atScan": compile_text(text_value(source, env))})
            else:
                record("macro-substitution", node, compile_text(text_value(node, env)))
        if kind == "String" and re.search(r"&[a-zA-Z_]", node.get("value", "")):
            record("possible-string-substitution", node, {"status": "depends-on-macrotext-setting"})
        if kind == "Message" and node["selector"]["kind"].startswith("Macro"):
            selector = node["selector"]
            by_name("message", selector, expression(selector), env)
            for child in children(selector):
                visit(child, env)
            if node["receiver"]:
                visit(node["receiver"], env)
            return
        if kind == "MethodCall" and node["callee"].get("kind") == "Message":
            selector = node["callee"]["selector"]
            if selector["kind"] == "Identifier" and name(selector) in ("EVAL", "EXEC"):
                record("message-" + name(selector).lower(), selector, {"status": "unknown-receiver"})
        if kind == "Call":
            callee, args = node["callee"], node["arguments"]
            fn = name(callee)
            arg = args[0] if args else {}
            if callee["kind"].startswith("Macro"):
                by_name("macro-name", callee, expression(callee), env)
                for child in children(callee):
                    visit(child, env)
                for child in args:
                    visit(child, env)
                return
            if fn == "DO":
                by_name("do", callee, arg, env)
            elif fn == "__DYNSN2SYM":
                by_name("symbol-lookup", callee, arg, env)
            elif fn == "__OBJSENDMSG" and len(args) >= 2:
                by_name("object-message", callee, args[1], env)
            elif fn == "TYPE":
                # The macro probe is compile-only. Never call Type on project text.
                record("type-expression", callee, compile_text(text_value(arg, env)), arg)
            elif fn == "HB_THREADSTART":
                target = next((a for a in args if a["kind"] not in ("Integer", "Double")), {})
                by_name("thread-start", callee, target, env)
            elif fn in ("HB_HRBGETFUNSYM", "HB_LIBGETFUNSYM") and len(args) >= 2:
                by_name("module-symbol", callee, args[1], env)
            elif fn == "__DBGSENDMSG" and len(args) >= 3:
                by_name("debug-message", callee, args[2], env)
            elif fn in ("HB_HRBLOAD", "HB_HRBRUN", "HB_HRBDO", "HB_LIBLOAD", "HB_DYNCALL",
                        "HB_COMPILE", "HB_COMPILEBUF", "HB_COMPILEFROMBUF", "__CLSASSOCTYPE", "HB_EXECMSG", "HB_INETPERIODCALLBACK"):
                record(fn.lower(), callee, {"status": "runtime-dependent"})
            elif fn == "HB_EXECFROMARRAY":
                if len(args) == 1 and arg.get("kind") == "Array":
                    packed = arg["children"]
                    target = packed[0] if packed else {}
                    if len(packed) > 1 and text_value(target, env) is None:
                        by_name("possible-array-message", callee, packed[1], env)
                    by_name("packed-array", callee, target, env)
                elif len(args) == 3:
                    by_name("array-message", callee, args[1], env)
                else:
                    by_name("array-function", callee, arg, env)
                    if len(args) == 2 and args[1]["kind"] != "Array":
                        by_name("possible-array-message", callee, args[1], env)
            elif fn == "HB_MACROBLOCK":
                record("compile-block", callee, compile_text(text_value(arg, env)), arg)
            elif fn == "EVAL":
                status = {"CodeBlock": "literal-block", "String": "string-receiver"}.get(
                    arg.get("kind"), "unknown-receiver")
                if arg.get("kind") == "Call" and name(arg["callee"]) == "__DYNSN2SYM":
                    status = "symbol-receiver"
                record("eval", callee, {"status": status, "receiverKind": arg.get("kind")}, arg)
            elif fn in ("AEVAL", "DBEVAL", "HB_HEVAL"):
                pos = 0 if fn == "DBEVAL" else 1
                block = args[pos] if len(args) > pos else {}
                record("callback-" + fn.lower(), callee, {"status": "callback",
                       "receiverKind": block.get("kind")}, block)
        # A flow boundary prevents carrying assignments between alternatives.
        if kind in ("If", "ForEach", "ForNext", "Sequence", "DoWhile", "DoCase"):
            for child in children(node):
                visit(child, env.copy())
            env.clear()
            return
        for child in children(node):
            child_role = None
            if kind == "DoProc" and child["kind"].startswith("Macro"):
                child_role = "macro-procedure"
            elif kind in ("AliasVar", "AliasExpr"):
                child_role = "macro-alias" if child is node["alias"] else "macro-aliased-name"
            elif kind == "Assignment" and child is node["left"]:
                child_role = "macro-write"
            elif kind == "Unary" and node.get("operator") in ("++", "--"):
                child_role = "macro-update"
            elif kind == "ByReference":
                child_role = "macro-reference"
            elif kind == "ExtVarList" or (kind == "ExtVarDef" and child is node["children"][0]):
                child_role = "macro-declaration"
            visit(child, env, child_role)
        if kind in ("Declaration", "Assignment"):
            if kind == "Declaration":
                key, rhs = name(node.get("name")), node.get("initializer")
            else:
                key = name(node["left"]) if node["left"]["kind"] == "Variable" else None
                rhs = node["right"] if node["operator"] == ":=" else None
            if key:
                env[key] = text_value(rhs, env)
        elif kind == "ByReference" and node["target"]["kind"] == "Variable":
            env.pop(name(node["target"]), None)

    for unit in tree["children"]:
        routine = unit["name"].get("value") if unit["kind"] == "Routine" else None
        visit(unit, {})
    return dict(complete=False, evidence="lexical-hints-only", sites=sites)
