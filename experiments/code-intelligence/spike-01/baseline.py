import json
import pathlib
import subprocess
import sys
import time
from collections import Counter, defaultdict

root, out = map(pathlib.Path, sys.argv[1:3])
queries = {
 "C1": [r"^\s*#command SEEK|HB_COMPAT_C53", r"HB_FUNC\( DBSEEK|SELF_SEEK\(|SUPER_SEEK\(|DBENTRYP_BIB.*seek|hb_cdxSeek|DBFCDX_GETFUNCTABLE|hb_rddInheritEx\(|hb_(ntx|nsx)Seek", r"hbSeek\(|dbSeek\(|^\s*SEEK "],
 "C2": [r"\bhb_itemCopy\b", r"hb_itemRawCpy|hb_itemClear\(|hb_gcRefInc\(|hb_xRefInc\(|HB_IS_(ENUM|EXTREF|MEMVAR)\( pSource"],
 "C3": [r"hb_compExprNewPlus\(|hb_compExprReducePlus\(|HB_P_PLUS[, :)]|hb_vmPlus\(|hb_xvmPlus\("],
 "C4": [r"hb_gcCollectAll\(|hb_gcItemRef\(|HB_GARBAGE_FUNCS|s_pLockedBlock|s_pDeletedBlock|hb_vmIsStackRef|hb_stackIsStackRef", r"hb_gcAll\(|HB_FUNC\( HB_GCALL"],
 "C5": [r"typedef struct _RDDFUNCS|\bRDDFUNCSCOUNT\b|sizeof\( RDDFUNCS|\bRDDFUNCS [*a-zA-Z_]", r"UR_SEEK|offsetof\( RDDFUNCS|pSubTable|\blprfsHost\b"],
 "A1": [r"HB_FUNC_TRANSLATE\( GETE|HB_FUNC\( GETENV|HB_FUNC_TRANSLATE\("],
 "A2": [r"HB_FUNC_STATIC\( _GETFUNCTABLE|HB_FUNCNAME\( _GETFUNCTABLE"],
 "A3": [r"HB_ISNIL\( 1 \)|#\s*define HB_ISNIL|#\s*define HB_IS_NIL"],
 "A4": [r"hb_cdxSeek|SUPER_SEEK\(|#define _SUPERTABLE"],
 "A5": [r"hb_xvmPlus\(|HB_P_PLUS[, :)]"],
 "A6": [r"HB_OS_WIN|HB_OS_UNIX|HB_OS_LINUX"],
}
scope = {
 "C1": ["include/hbapirdd.h","include/std.ch","src/rdd","tests","contrib/hbtest"],
 "C2": ["src","include","contrib"],
 "C3": ["src","include"],
 "C4": ["src","include","tests"],
 "C5": ["src/rdd","include/hbapirdd.h","contrib"],
 "A1": ["src/rtl/gete.c","include/hbdefs.h"],
 "A2": ["src/rdd"],
 "A3": ["src/rdd/dbcmd.c","include"],
 "A4": ["src/rdd","include/hbapirdd.h"],
 "A5": ["src","include"],
 "A6": ["src/rtl/filesys.c","include/hbsetup.h"],
}
out.mkdir(parents=True, exist_ok=True)
summary = {}
for case, patterns in queries.items():
    paths = [p for p in scope[case] if (root / p).exists()]
    hits = set()
    traces = []
    for pattern in patterns:
        command = ["rg", "-nH", "--no-heading", pattern, *paths]
        start = time.perf_counter_ns()
        result = subprocess.run(command, cwd=root, capture_output=True)
        elapsed = (time.perf_counter_ns() - start) / 1e6
        assert result.returncode in (0, 1), result.stderr
        hits.update(line.split(b":", 1)[0] for line in result.stdout.splitlines())
        traces.append(dict(command=command, ms=elapsed, bytes=len(result.stdout),
                           lines=result.stdout.count(b"\n")))
        (out / f"{case}-{len(traces)}.txt").write_bytes(result.stdout)
    summary[case] = dict(searches=len(traces), distinct_hit_files=len(hits),
                         operations=traces)
(out / "baseline.json").write_text(json.dumps(summary, indent=2))
