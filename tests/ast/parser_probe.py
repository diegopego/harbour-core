"""Instrument only the temporary parser compiled by build-probe.sh."""
from pathlib import Path
import sys

parser = Path("src/compiler/harbour.yyc").read_text()
hooks = {
    "#if HB_COMP_YYDEBUG || YYERROR_VERBOSE || 0": "#if 1 /* AST symbol names */",
    "  /* Shift the lookahead token.  */": r'''
  /* Copy the value before a grammar action can consume or free it. */
  {
     const char * text = NULL;
     HB_SIZE length = 0, origin = 0, joinId = 0, i;
     switch( yychar )
     {
        case IDENTIFIER:
        case DOIDENT:
        case MACROVAR:
        case MACROTEXT:
           text = yylval.string;
           joinId = yylval.joinId;
           length = text ? strlen( text ) : 0;
           origin = yylval.origin;
           break;
#ifdef HB_NOMINAL_TEST
        case AS_NUMERIC:
        case '(':
           origin = yylval.origin;
           break;
#endif
        case AS_DATE:
        case AS_VARIANT:
           text = yylval.string;
           length = strlen( text );
#ifdef HB_SHAPE_TEST
           if( yychar == AS_VARIANT )
              origin = yylval.origin;
#endif
           break;
        case RETURN:
           origin = yylval.origin;
           break;
        case LITERAL:
           joinId = pComp->pLex->literalJoin;
           origin = pComp->pLex->literalOrigin;
           text = yylval.valChar.string;
           length = yylval.valChar.length;
           break;
     }
     if( joinId )
        fprintf( stderr, "shift\t%s\tj%lu\t", yytname[ yytoken ], ( unsigned long ) joinId );
     else if( yychar == LITERAL && ! origin && pComp->pLex->quotedOrigin )
        fprintf( stderr, "shift\tLITERAL\tq%lu\t", ( unsigned long ) pComp->pLex->quotedOrigin );
     else
        fprintf( stderr, "shift\t%s\t%lu\t", yytname[ yytoken ], ( unsigned long ) origin );
     if( text )
        for( i = 0; i < length; ++i )
           fprintf( stderr, "%02x", ( unsigned char ) text[ i ] );
     else if( yychar == FUNCTION || yychar == PROCEDURE )
        fprintf( stderr, "%d", yylval.iNumber );
     else if( yychar == NUM_LONG || yychar == NUM_DATE )
        fprintf( stderr, "%lld", ( long long ) yylval.valLong.lNumber );
     else if( yychar == NUM_DOUBLE )
        fprintf( stderr, "%.17g", yylval.valDouble.dNumber );
     else if( yychar == TIMESTAMP )
        fprintf( stderr, "%ld:%ld", yylval.valTimeStamp.date, yylval.valTimeStamp.time );
     fputc( '\n', stderr );
  }
''',
    '  YY_SYMBOL_PRINT ("-> $$ =", yyr1[yyn], &yyval, &yyloc);': r'''
  /* Emit after the action so native AST records precede their reduction. */
  fprintf( stderr, "reduce\t%s\t%d\n", yytname[ yyr1[ yyn ] ], yylen );
  /* Use the grammar's value for contextual keywords, including abbreviations. */
  if( yylen == 1 && strcmp( yytname[ yyr1[ yyn ] ], "IdentName" ) == 0 &&
      strcmp( yytname[ yystos[ *yyssp ] ], "IDENTIFIER" ) != 0 )
  {
     const unsigned char * name = ( const unsigned char * ) yyval.string;
     fprintf( stderr, "identifier\tIDENTIFIER\t%s%lu\t", yyvsp[ 0 ].joinId ? "j" : "",
              ( unsigned long ) ( yyvsp[ 0 ].joinId ? yyvsp[ 0 ].joinId : yyvsp[ 0 ].origin ) );
     while( *name )
        fprintf( stderr, "%02x", *name++ );
     fputc( '\n', stderr );
  }
  YY_SYMBOL_PRINT ("-> $$ =", yyr1[yyn], &yyval, &yyloc);''',
    "yyacceptlab:": r'''yyacceptlab:
  fputs( "accepted\n", stderr );''',
}
for anchor, replacement in hooks.items():
    if parser.count(anchor) != 1:
        raise SystemExit("unrecognized parser skeleton at " + anchor)
    parser = parser.replace(anchor, replacement)
Path(sys.argv[1]).write_text(parser)
