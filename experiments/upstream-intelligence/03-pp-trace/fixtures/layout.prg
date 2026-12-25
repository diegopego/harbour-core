#include "pair.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( "Olá", PAIR( Tick(),	Tick() ) ) // Tick ignorado
   QOut( s_cCalls )
RETURN

#include "functions.ch"
