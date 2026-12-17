#pragma RECURSELEVEL(5)
#xtranslate Dobro( <x> ) => Dobro <@> ( <x> )
PROCEDURE Main()
   OutStd( Dobro( 21 ), hb_eol() )
   RETURN

FUNCTION Dobro( n )
   RETURN n * 2
