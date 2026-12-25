#include "series.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( SAME( Tick(), Tick() ), SAME( Tick(), Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
