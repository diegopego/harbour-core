#include "chain.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( ORIGIN() + Tick() )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
