PROCEDURE Main()
   LOCAL cName := "DynPrice"
   LOCAL bCall := {|| &cName.( 7 ) }
   cName := "DynOther"
   OutStd( Eval( bCall ), hb_eol() )
   RETURN
FUNCTION DynPrice( n )
   RETURN n * 2
FUNCTION DynOther( n )
   RETURN n * 3
