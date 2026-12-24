#!/usr/bin/python3
"""Registra a receita, preservando o argv entregue ao GCC do sistema."""

import hashlib
import json
import os
import sys
from pathlib import Path

compiler = "/usr/bin/gcc"
arguments = [compiler, *sys.argv[1:]]
if "-c" in arguments:
    source, = [value for value in arguments if value.endswith(".c") and Path(value).is_file()]
    recipe = {"directory": os.getcwd(), "file": str(Path(source).resolve()), "arguments": arguments}
    encoded = json.dumps(recipe).encode()
    records = Path(os.environ["HARBOUR_CAPTURE"])
    (records / hashlib.sha256(encoded).hexdigest()).write_bytes(encoded)

os.execv(compiler, arguments)
