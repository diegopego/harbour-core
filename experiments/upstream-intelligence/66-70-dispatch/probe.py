"""Private ST overlay. No user-selected programs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

lab = Path(__file__).resolve().parent
root = lab.parents[2]
sys.path[:0] = [str(lab.parent / "hbci/hbci_runtime"), str(lab.parent / "61-65-effects")]
from isolated import limits
from runtime_probe import instrument_vm

hbmk = root / "bin/linux/gcc/hbmk2"


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def overlay(area):
    shutil.copy(lab / "fixtures/vm-probe.inc", area)
    proof = instrument_vm(root, area)
    vm = area / "hvm.c"
    data = vm.read_text()
    for op, args in (("SEND", "HB_PCODE_MKUSHORT( &pCode[ 1 ] )"), ("SENDSHORT", "pCode[ 1 ]")):
        anchor = f"         case HB_P_{op}:\n"
        assert data.count(anchor) == 1
        data = data.replace(anchor, anchor + f"            sendSite( {args}, pCode - hbciCodeBase );\n")
    anchor = "   hb_vmExecute( pBlock->item.asBlock.value->pCode,"
    assert data.count(anchor) == 1
    vm.write_text(data.replace(anchor, "   evalSite( pBlock );\n" + anchor))
    proof["instrumented"] = digest(vm)
    with (area / "hvmall.c").open("a") as stream:
        stream.write("""
static unsigned providerOf( const HB_STACK_STATE * state )
{
   return s_pClasses[ state->uiClass ]->pMethods[ state->uiMethod ].uiSprClass;
}
""")
    source = (root / "src/vm/classes.c").read_text()
    for anchor, hook in [
        ("      hb_retni( uiClass );", r"""
      if( uiClass && strcmp( szClassName, "HBCLASS" ) != 0 )
      {
         prefix();
         fprintf( stderr, "[\"class\",%u,\"%s\"]\n", uiClass, szClassName );
      }"""),
        ("      pClass->nOpFlags |= nOpFlags;", r"""
      if( hb_stricmp( szMessage, "RESULT" ) == 0 )
      {
         prefix();
         fprintf( stderr, "[\"register\",%u,\"%s\",\"%s\"]\n",
                  uiClass, szMessage, pNewMeth->pFuncSym->szName );
      }""")]:
        assert source.count(anchor) == 1
        source = source.replace(anchor, anchor + hook)
    (area / "classes.c").write_text(source)
    proof.update(classes=digest(area / "classes.c"), entry=digest(area / "hvmall.c"))
    subprocess.run(["gcc", "-O1", "-I", root / "include", "-I", root / "src/vm",
                    "-c", "hvmall.c"], cwd=area, check=True)
    return proof


def build(area, folder, provider="provider.prg"):
    product = area / "fixture"
    subprocess.run([hbmk, folder / "dispatch.prg", folder / provider, area / "hvmall.o",
                    "-i" + str(folder), "-main=MAIN", "-gtcgi", "-gc0", "-q0", "-quiet",
                    "-map", "-workdir=" + str(area), "-o" + str(product)], cwd=area, check=True, stdout=sys.stderr)
    # The ST hook checks the resolved function pointer against this very
    # definition. Confirm its unique final address lies inside provider.o.
    import re
    link_map = area / "fixture.map"
    symbol = "HB_FUN_EXTERNALRESULT"
    text = link_map.read_text()
    obj = area / Path(provider).with_suffix(".o").name
    (start, length), = re.findall(r"^ \.text\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+) " +
                               re.escape(str(obj)) + "$", text, re.M)
    address, = re.findall(r"^\s+(0x[0-9a-f]+)\s+" + symbol + "$", text, re.M)
    nm = subprocess.check_output(["nm", "-g", "--defined-only", product], text=True)
    final, = re.findall(r"^([0-9a-f]+) T " + symbol + "$", nm, re.M)
    assert int(start, 16) <= int(final, 16) == int(address, 16) < int(start, 16) + int(length, 16)
    selection = dict(symbol=symbol, provider=obj.name, unit=provider, source=digest(folder / provider),
                     address=address, map=digest(link_map), artifact=digest(product))
    (area / "definition.json").write_text(json.dumps(selection))
    return product


def run(product, args=(), files=()):
    session, artifact = uuid.uuid4().hex, digest(product)
    cmd = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
           "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
           "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
           "--ro-bind", product, "/fixture", "--tmpfs", "/work", "--chdir", "/work"]
    for file in files:
        cmd.extend(["--ro-bind", file, "/work/" + file.name])
    proc = subprocess.run([*cmd, "--", "/fixture", *args], env=dict(PATH=os.defpath, LC_ALL="C",
                          HOME="/work", TMPDIR="/work", SESSION=session, PRODUCT=artifact),
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=9, preexec_fn=limits)
    assert proc.returncode == 0 and artifact == digest(product), (proc.returncode, proc.stdout[:600], proc.stderr[-800:])
    events = []
    for seq, line in enumerate(proc.stderr.splitlines(), 1):
        sid, sha, number, data = line.split(" ", 3)
        assert (sid, sha, int(number)) == (session, artifact, seq)
        events.append(json.loads(data))
    if product.name == "fixture":
        selection = json.loads((product.parent / "definition.json").read_text())
        assert selection["artifact"] == artifact
        events.insert(0, ["link", selection])
    return dict(session=session, artifact=artifact, thread="ST", events=events, stdout=proc.stdout)


if __name__ == "__main__":
    area = Path(sys.argv[1])
    proof = overlay(area)
    print(json.dumps(dict(proof=proof, **run(build(area, lab / "fixtures")))))
