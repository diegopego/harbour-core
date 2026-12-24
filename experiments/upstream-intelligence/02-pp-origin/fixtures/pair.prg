#include "pair.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( PAIR( Tick(), Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
