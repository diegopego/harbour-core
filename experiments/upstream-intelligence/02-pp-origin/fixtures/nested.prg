#include "nested.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( OUTER( Left, Hit ) )
   QOut( INTRODUCED )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
