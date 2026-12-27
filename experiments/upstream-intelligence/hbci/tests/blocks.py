"""Compare observer positions against the independently emitted gc0 byte array."""
import json
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
sys.path.insert(0, str(TOOL / "hbci_runtime"))
from build import sha
from live import invoke, recipe
from transport import decode

area, installation = map(Path, sys.argv[1:])
source = area / "blocks.prg"
source.write_text("""FUNCTION Blocks()
   RETURN {|| {|| BlockLeaf() + BlockLeaf() } }

FUNCTION Extended()
   RETURN {||
      IF .F.
         BlockLeaf()
      ENDIF
      RETURN BlockLeaf()
   }

STATIC FUNCTION BlockLeaf()
   RETURN 7
""")
config = recipe(area, source, [], [], 0, installation=installation, cwd=area)
binary = config["compiler"]["path"]
session = uuid4().hex
events = area / "compiler.tsv"
status, artifacts, _, elapsed = invoke(config, binary, area / "generated", session, events)
assert status.returncode == 0, status.stderr
reference = json.loads((installation / "build/build.json").read_text())["binaries"]["reference"]["path"]
clean, expected, _, _ = invoke(config, reference, area / "reference")
product = artifacts["blocks.c"]
assert clean.returncode == 0 and product == expected["blocks.c"]

evidence = decode(events.read_bytes(), session, config, status.returncode)["evidence"]
opcodes = re.findall(r"^\s*(HB_P_[A-Z0-9_]+)\s*(?:=\s*0)?\s*,", (CORE / "include/hbpcode.h").read_text(), re.M)
opcode = opcodes.index("HB_P_PUSHFUNCSYM")
results = {}
for routine, lines in (("BLOCKS", {2}), ("EXTENDED", {7, 9})):
    _, body = product.decode().split(f"HB_FUNC( {routine} )\n{{", 1)
    array = re.search(r"pcode\[\]\s*=\s*\{([^}]+)", body, re.I)[1]
    code = bytes(map(int, re.findall(r"\d+", array)))
    calls = [fact for fact in evidence["call_emissions"] if fact["site"] and fact["site"]["line"] in lines
             and evidence["symbols"][fact["symbol"]]["name"] == "BLOCKLEAF"]
    assert calls, evidence["call_emissions"]
    if routine == "BLOCKS":
        assert len(calls) == 2 and len({fact["site"]["column"] for fact in calls}) == 2, calls
        assert len({fact["final_offset"] for fact in calls}) == 2, calls
    for fact in calls:
        final = fact["final_offset"]
        if final is None:
            assert fact["site"]["line"] == 7, fact
            continue
        slot = evidence["symbols"][fact["symbol"]]["slot"]
        assert code[final:final + 3] == bytes([opcode]) + slot.to_bytes(2, "little"), fact
        base = fact["final_block"]["base"]
        assert code[base - 2] == opcodes.index("HB_P_PUSHBLOCKSHORT"), fact
        assert base <= final < base - 2 + code[base - 1], fact
        assert fact["final_block"]["offset"] == final - base, fact
        fact["slot"] = slot
    results[routine] = calls
print(json.dumps(dict(blocks=results, gc0_sha256=sha(product), product_bytes=len(product),
                      compiler_ms=elapsed, dead_branch_emitted=any(
                          fact["site"]["line"] == 7 for fact in results["EXTENDED"])), indent=2))
