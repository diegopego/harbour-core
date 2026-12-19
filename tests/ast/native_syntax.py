"""Insert C observers into a private Bison parser copy, without reading grammar rules."""
from pathlib import Path
import sys

from bison_skeleton import instrument, parser_path

source = parser_path().read_text()
hooks = {
    "#if HB_COMP_YYDEBUG || YYERROR_VERBOSE || 0": "#if 1 /* native symbol names */",
    "  YYSTYPE yyval;": """  YYSTYPE yyval;
  HB_SIZE * astStack = ( HB_SIZE * ) hb_xgrabz( ( YYMAXDEPTH + 1 ) * sizeof( HB_SIZE ) );""",
    "  /* Shift the lookahead token.  */": """
  if( yychar != YYEOF )
    hb_compAstSyntax( pComp, astStack + ( yyssp - yyss ) + 1, 0,
                      yytname[ yytoken ], 0,
                      yychar == IDENTIFIER || yychar == DOIDENT || yychar == MACROVAR ||
                      yychar == MACROTEXT || yychar == STEP || yychar == TO ||
                      yychar == IN || yychar == EXTERN || yychar == DYNAMIC ||
                      yychar == ANNOUNCE || yychar == LOCAL ? yylval.origin : 0 );
  /* Shift the lookahead token.  */""",
    '  YY_SYMBOL_PRINT ("-> $$ =", yyr1[yyn], &yyval, &yyloc);': """
  hb_compAstSyntax( pComp, astStack + ( yyssp - yyss ) + 1 - yylen, yylen,
                    yytname[ yyr1[ yyn ] ], yyn, 0 );
  YY_SYMBOL_PRINT ("-> $$ =", yyr1[yyn], &yyval, &yyloc);""",
    "yyreturn:": "yyreturn:\n  hb_xfree( astStack );",
}
Path(sys.argv[1]).write_text(instrument(source, hooks))
