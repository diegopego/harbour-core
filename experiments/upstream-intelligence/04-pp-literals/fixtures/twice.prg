#include "twice.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( BOTH( Tick() ), BOTH( Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
