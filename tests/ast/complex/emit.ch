#ifdef AUDIT
   #xtranslate HB_EMIT( <v>, <s> ) => EmitValue( {|| <v> }, <v>, <"v">, <s> )
#else
   #xtranslate HB_EMIT( <v>, <s> ) => EmitValue( {|| <v> }, <v>, "fixed", <s> )
#endif

#ifdef IMPLICIT_READ
   #xcommand LEIA NOME => OutStd( Eval( {|| cNome } ), hb_eol() )
#else
   #xcommand LEIA NOME => OutStd( "fixed", hb_eol() )
#endif
