"""Match known Bison C skeletons. Never infer or modify grammar productions."""
from pathlib import Path
import os


def parser_path():
    generated = os.getenv("HB_AST_PARSER_DIR")
    return Path(generated) / "harboury.c" if generated else Path("src/compiler/harbour.yyc")


def instrument(source, hooks):
    # Bison 3.8.2 uses a typed symbol and a different cleanup label.
    substitutions = {}
    if "YYSYMBOL_YYEOF" in source:
        substitutions = {
            "#if HB_COMP_YYDEBUG || YYERROR_VERBOSE || 0": "#if HB_COMP_YYDEBUG || 0",
            'YY_SYMBOL_PRINT ("-> $$ =", yyr1[yyn],':
            'YY_SYMBOL_PRINT ("-> $$ =", YY_CAST (yysymbol_kind_t, yyr1[yyn]),',
            "yyreturn:": "yyreturnlab:",
            "yychar != YYEOF": "yychar != HB_COMP_YYEOF",
        }
    for anchor, code in hooks.items():
        for old, new in substitutions.items():
            anchor = anchor.replace(old, new)
            code = code.replace(old, new)
        if source.count(anchor) != 1:
            raise SystemExit("Unsupported Bison skeleton at " + anchor)
        source = source.replace(anchor, code)
    return source
