#include "hbclass.ch"

CREATE CLASS Runner
   METHOD Eval( n ) INLINE n * 4
   METHOD Price( n ) INLINE n * 5
ENDCLASS

PROCEDURE Main()
   LOCAL oRunner := Runner():New()
   LOCAL cMethod := "Price"
   OutStd( Eval( oRunner, 7 ), hb_eol() )
   OutStd( hb_ExecFromArray( oRunner, cMethod, { 7 } ), hb_eol() )
   OutStd( oRunner:&cMethod.( 7 ), hb_eol() )
   OutStd( __objSendMsg( oRunner, cMethod, 7 ), hb_eol() )
   RETURN
