#include "rules.ch"

PROCEDURE Main()
   PRIVATE cNome := "dynamic"
   PRIVATE cCliente := "wrong"
   REGISTRE INICIO
   RunFirst()
   Other()
   RETURN

STATIC PROCEDURE RunFirst()
   LOCAL cNome := "first"
   LOCAL cKey := "cNome"
   REGISTRE ;
      cNoMe COM "cNome"  // cNome
   LEIA NOME
   OutStd( &cKey, M->cNome, hb_eol() )
   RETURN

PROCEDURE EmitValue( bRead, cDirect, cLabel, cSuffix )
   OutStd( Eval( bRead ), cDirect, cLabel, cSuffix, hb_eol() )
   RETURN
