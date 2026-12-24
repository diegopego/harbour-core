#include "double.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( DOUBLE( Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
