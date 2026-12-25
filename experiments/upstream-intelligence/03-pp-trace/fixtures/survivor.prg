#include "survivor.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( OUT( Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
