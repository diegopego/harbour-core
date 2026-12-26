"""Validate the observer stream and project its native identities."""
from bisect import bisect_right
from collections import Counter
import errno
import os

from build import sha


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


def decode(payload, run, recipe, status):
    lines = payload.splitlines(keepends=True)
    require(len(lines) >= 3 and all(line.endswith(b"\n") for line in lines), "fluxo truncado")
    footer = lines[-1].decode("ascii").strip().split("\t")
    require(footer == ["end", str(len(lines) - 1), checksum(b"".join(lines[:-1])), str(status)],
            "fim, contagem, checksum ou status incompatível")
    require(lines[0] == f"begin\t1\t{run}\tcompiler-prg\n".encode(), "início ou execução incompatível")

    ids = set()
    documents, tokens, owners, params, expressions = {}, {}, {}, {}, {}
    references, live, modules, emissions, reports = [], set(), [], [], []
    include_paths, defines, misses, configs = [], [], [], []
    counters = Counter()
    widths = {"file": 9, "bytes": 3, "close": 1, "miss": 2, "include-path": 1,
              "define": 2, "config": 4, "module": 1, "token": 5, "owner": 2, "param": 4,
              "expr": 3, "bind": 4, "retire": 1, "emit": 2, "result": 2}

    def new(value):
        number = int(value)
        require(number > 0 and number not in ids, "ID nativo duplicado")
        ids.add(number)
        return number

    for raw in lines[1:-1]:
        kind, *fields = raw[:-1].decode("ascii").split("\t")
        require(len(fields) == widths.get(kind), f"registro inválido: {kind}")
        counters[kind] += 1
        if kind == "file":
            entry = new(fields[0])
            path = absolute(recipe["cwd"], text(fields[1]))
            stamp = list(map(int, fields[2:]))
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
        elif kind == "include-path":
            include_paths.append(absolute(recipe["cwd"], text(fields[0])))
        elif kind == "define":
            defines.append([text(fields[0]), text(fields[1])])
        elif kind == "config":
            configs.append(list(map(int, fields)))
        elif kind == "module":
            modules.append(absolute(recipe["cwd"], text(fields[0])))
        elif kind == "token":
            entry = new(fields[0])
            file_id, offset = map(int, fields[1:3])
            origin = bytes.fromhex(fields[3])
            if file_id:
                require(file_id in documents and offset >= 0 and origin, "origem pendente")
            else:
                require(offset == -1 and not origin, "origem indireta incompatível")
            tokens[entry] = (file_id, offset, origin, bytes.fromhex(fields[4]))
        elif kind == "owner":
            owners[new(fields[0])] = text(fields[1])
        elif kind == "param":
            entry, owner, token, slot = new(fields[0]), *map(int, fields[1:])
            require(owner in owners and token in tokens and slot > 0, "parâmetro pendente")
            params[entry] = (owner, token, slot)
        elif kind == "expr":
            entry, owner, token = new(fields[0]), *map(int, fields[1:])
            require(owner in owners and token in tokens, "expressão pendente")
            expressions[entry] = (owner, token)
            live.add(entry)
        elif kind == "retire":
            entry = int(fields[0])
            require(entry in live, "fim de expressão incompatível")
            live.remove(entry)
        elif kind == "bind":
            expression, target, slot = map(int, fields[:3])
            owner, token = expressions[expression]
            require(expression in live and target in params and (owner, slot) == params[target][::2]
                    and fields[3] in ("R", "W"), "vínculo pendente ou incompatível")
            references.append((target, token, fields[3]))
        elif kind == "emit":
            emissions.append(list(map(int, fields)))
        elif kind == "result":
            reports.append(list(map(int, fields)))

    require(not live and all(doc["closed"] for doc in documents.values()), "IDs pendentes no encerramento")
    require(status == 0 and reports == [[0, 0]], "compilação inválida")
    require(emissions == [[0, recipe["mode"]]], "modalidade de emissão incompatível")
    require(len(configs) == 1 and configs[0][:3] == [1, 1, 0], "opções efetivas incompatíveis")
    require([os.path.normpath(path) for path in include_paths] == recipe["includes"],
            "ordem efetiva de includes incompatível")
    require(defines == [(item + ("=" if "=" not in item else "")).split("=", 1)
                        for item in recipe["defines"]], "defines efetivos incompatíveis")
    require(modules == [recipe["unit"]], "fora do recorte de um módulo PRG")
    require(any(doc["path"] == modules[0] for doc in documents.values()), "PRG sem abertura observada")

    def location(token):
        file_id, begin, origin, name = tokens[token]
        if not file_id:
            return None
        doc = documents[file_id]
        end = begin + len(origin)
        require(doc["data"][begin:end] == origin, "bytes da origem incompatíveis com a revisão")
        if origin.upper() != name:
            return None
        line = bisect_right(doc["lines"], begin - 1)
        return dict(file=doc["path"], line=line, column=begin - doc["lines"][line - 1],
                    start=begin, end=end, name=name.decode("ascii"))

    declarations = {}
    for identity, (owner, token, _) in params.items():
        point = location(token)
        if point:
            declarations[identity] = dict(point, owner=owners[owner], identity=identity)
    usage = {}
    for target, token, role in references:
        point = location(token)
        if point and target in declarations:
            require(point["name"] == declarations[target]["name"], "assinatura nativa incompatível")
            key = (target, point["file"], point["start"], point["end"])
            entry = usage.setdefault(key, dict(point, identity=target, access=set()))
            entry["access"].add(role)
    for entry in usage.values():
        entry["access"] = "".join(sorted(entry["access"]))

    dependencies = {}
    require(not ({doc["path"] for doc in documents.values()} & {miss["path"] for miss in misses}),
            "o mesmo caminho mudou de disponibilidade durante a coleta")
    for doc in documents.values():
        stored = dict(path=doc["path"], stamp=doc["stamp"], sha256=sha(doc["data"]))
        require(dependencies.setdefault(doc["path"], stored) == stored, "revisões misturadas em aberturas do PP")
    evidence = dict(counts=dict(counters), emissions=emissions, include_paths=include_paths,
                    defines=defines, config=configs[0], standard="regras padrão embutidas", attempts=misses)
    return declarations, list(usage.values()), list(dependencies.values()), evidence
