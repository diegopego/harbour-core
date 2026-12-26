#!/usr/bin/env python3
"""Índice local de evidências Harbour do Upstream 16."""
import argparse
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from adapters import import_sample
from queries import activate, context, freshness, original, query
from storage import LAB, connect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("import")
    commands.add_parser("status")
    check = commands.add_parser("evidence")
    check.add_argument("series", type=int)
    check.add_argument("pointer")
    state = commands.add_parser("activate")
    state.add_argument("build")
    state.add_argument("--overlay", type=Path)
    for mode in ("at", "uses", "method", "bridge"):
        sub = commands.add_parser(mode)
        sub.add_argument("unit")
        sub.add_argument("--profile")
        sub.add_argument("--series", type=int)
        sub.add_argument("--revision")
        sub.add_argument("--view", choices=("historical", "compatible", "current"), default="historical")
        if mode == "at":
            sub.add_argument("line", type=int)
            sub.add_argument("column", type=int, nargs="?")
            sub.add_argument("--path")
        elif mode == "bridge":
            sub.add_argument("name", nargs="?")
            sub.add_argument("--build")
        else:
            sub.add_argument("name")
    args = vars(parser.parse_args())
    path, command = args.pop("db"), args.pop("command")
    try:
        db = connect(path, create=command == "import")
        with db:
            if command == "import":
                start = perf_counter()
                sizes = import_sample(db, json.loads((LAB / "sample.json").read_text()))
                reply = dict(bytes_publicados_e_descompactados=sizes, milliseconds=(perf_counter()-start)*1000)
            elif command == "status":
                reply = freshness(db, context(db))
            elif command == "evidence":
                reply = original(db, **args)
            elif command == "activate":
                overlay = args["overlay"]
                activate(db, args["build"], json.loads(overlay.read_text()) if overlay else {})
                reply = {"build": args["build"]}
            else:
                reply = query(db, mode=command, **args)
        db.close()
        print(json.dumps(reply, ensure_ascii=False, separators=(",", ":")))
    except (ValueError, TypeError, KeyError, IndexError, OSError, sqlite3.Error) as error:
        print(json.dumps({"status": "inválido", "reason": str(error)}, ensure_ascii=False))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
