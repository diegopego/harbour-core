#xcommand FUNCTION <!nome!>( <!arg!> ) => FUNCTION <nome>( <arg> ) <@>
PROCEDURE Main()
   OutStd( Dobro( 21 ), hb_eol() )
   RETURN
FUNCTION Dobro( n )
   RETURN n * 2
