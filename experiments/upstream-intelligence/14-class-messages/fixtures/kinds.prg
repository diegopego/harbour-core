#include "hbclass.ch"
#xtranslate SEND_TARGET( <o> ) => <o>:Target()

PROCEDURE Main()
   LOCAL o := Sample()
   OutStd( Target( 1 ), Eval( @Target(), 2 ), o:Target(), SEND_TARGET( o ) )
   RETURN

STATIC FUNCTION Target( n )
   RETURN n + 10

CREATE CLASS Sample
   METHOD Target()
ENDCLASS

METHOD Target() CLASS Sample
   RETURN "M"
