STATIC s_cCalls := ""

PROCEDURE Main()
	QOut( "é Tick()", Tick(), Tick() ) // Tick()
	QOut( s_cCalls )
RETURN

#include "functions.ch"
