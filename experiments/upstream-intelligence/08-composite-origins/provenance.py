"""Read explicit native identity events and resolve ordered byte contributions."""
from collections import Counter


class Trace:
    def __init__(self, raw, count, sources):
        self.nodes = {}
        self.outputs = {}
        self.events = Counter()
        self.joins = 0
        self.lifecycles = {}
        self.sources = sources
        self.reuse = set()
        live, predefined = set(), set()
        pending = None
        retired = []
        expansion = None

        def identify(token):
            if token not in self.nodes:
                self.nodes[token] = {"kind": "root"}
                live.add(token)
            assert token in live and token > 0

        def introduce(token, node):
            assert token not in self.nodes and token > 0
            self.nodes[token] = node
            live.add(token)

        for line in raw.decode().splitlines():
            event, *fields = line.split("\t")
            self.events[event] += 1
            if pending:
                assert event == ("rewrite", "free", "join-result")[len(retired)]
            if event == "expansion":
                identifier, path, line_number, rule = fields
                assert int(identifier) == self.events[event]
                path, _ = sources.read(path)
                expansion = {"id": int(identifier), "path": path, "line": int(line_number), "rule": rule}
            elif event == "physical":
                identifier, file, start, end = fields
                path, data = sources.read(file)
                start, end = int(start), int(end)
                origin = None
                if data is not None and 0 <= start < end <= len(data):
                    origin = {"path": path, "range": [start, end],
                              "sha256": sources.files[path]["sha256"], "hex": data[start:end].hex()}
                introduce(int(identifier), {"kind": "root", "origin": origin})
            elif event in ("copy", "literal"):
                if event == "copy":
                    exp, marker_index, occurrence, match, source, target = map(int, fields[:6])
                    extra = {"marker": bytes.fromhex(fields[6]).decode(), "marker_index": marker_index,
                             "occurrence": occurrence, "match": match}
                else:
                    exp, source, target = map(int, fields)
                    extra = {}
                assert source < target and exp == expansion["id"]
                identify(source)
                introduce(target, {"kind": event, "source": source, "expansion": expansion, **extra})
            elif event == "predefined":
                identifier, = map(int, fields)
                assert identifier in live and self.nodes[identifier]["kind"] == "root"
                predefined.add(identifier)
                self.nodes[identifier]["predefined"] = True
            elif event == "join-input":
                left, right = map(int, fields[:2])
                left_value, right_value = map(bytes.fromhex, fields[2:])
                identify(left)
                identify(right)
                assert left != right and left_value and right_value
                pending = (left, right, left_value, right_value)
            elif event == "join-result":
                identifier, value = fields
                target = int(identifier)
                left, right, left_value, right_value = pending
                assert retired == [left, right] and max(left, right) < target
                assert bytes.fromhex(value) == left_value + right_value
                introduce(target, {"kind": "join", "operands": [[left, left_value.hex()],
                                                                 [right, right_value.hex()]],
                                   "hex": value})
                self.joins += 1
                pending = None
                retired = []
            elif event in ("rewrite", "free"):
                identifier, = map(int, fields)
                live.remove(identifier)
                self.lifecycles[identifier] = event
                if pending:
                    retired.append(identifier)
            elif event == "output":
                seq, token = map(int, fields)
                assert seq == self.events[event] and (not token or token in live)
                self.outputs[seq] = token
            elif event == "reuse":
                identifier, = map(int, fields)
                assert identifier not in self.nodes and identifier not in self.reuse
                self.reuse.add(identifier)
            else:
                raise ValueError(event)
        assert pending is None and live <= predefined and len(self.outputs) == count
        assert self.reuse <= self.nodes.keys()

    def slice(self, roots):
        nodes = {}
        todo = list(roots)
        while todo:
            token = todo.pop()
            if not token or str(token) in nodes:
                continue
            node = self.nodes[token]
            nodes[str(token)] = node
            if node["kind"] == "join":
                todo.extend(identifier for identifier, _ in node["operands"])
            elif node["kind"] in ("copy", "literal"):
                todo.append(node["source"])
        return nodes


def fragments(nodes, token, word):
    """Use the joined offsets from native values, carrying ancestor edges."""
    answer = []
    pending = [(token, word, 0, [])]
    while pending:
        identifier, value, start, chain = pending.pop()
        node = nodes[str(identifier)] if identifier else {"kind": "root"}
        kind = node["kind"]
        if kind == "join":
            (left, lhs), (right, rhs) = node["operands"]
            lhs, rhs = bytes.fromhex(lhs), bytes.fromhex(rhs)
            if (not 0 < left < identifier or not 0 < right < identifier
                    or left == right or not lhs or not rhs
                    or lhs + rhs != value or bytes.fromhex(node["hex"]) != value):
                raise ValueError("junção inconsistente")
            pending.append((right, rhs, start + len(lhs), [*chain, [identifier, 1]]))
            pending.append((left, lhs, start, [*chain, [identifier, 0]]))
        elif kind in ("copy", "literal"):
            source = node["source"]
            if not 0 < source < identifier:
                raise ValueError("identidade ascendente inválida")
            pending.append((source, value, start, [*chain, [identifier, None]]))
        elif kind == "root":
            origin = node.get("origin")
            reason = None
            if not origin:
                reason = ("sem_identidade_no_retorno" if not identifier else
                          "raiz_predefinida" if node.get("predefined") else "raiz_sem_coordenada")
            elif bytes.fromhex(origin["hex"]) != value:
                origin = None
                reason = "bytes_da_raiz_divergentes"
            answer.append({"pp_range": [start, start + len(value)], "value": value.decode("ascii"),
                           "root": identifier or None, "chain": chain[::-1],
                           "origin": origin, "reason": reason})
        else:
            raise ValueError(kind)
    if b"".join(fragment["value"].encode() for fragment in answer) != word:
        raise ValueError("reconstrução divergente")
    return answer


def classification(parts):
    known = sum(part["origin"] is not None for part in parts)
    if not known:
        return "desconhecida"
    if known < len(parts):
        return "parcial"
    return "simples" if known == 1 else "composta_completa"
