PROCEDURE Main()
   LOCAL x := WrappedValue()
   LOCAL a := { x }
   LOCAL h := { "amount" => a[ 1 ] }
   x := 5.5
   OutStd( ValType( x ) + " " + ValType( h[ "amount" ] + 1 ) + hb_eol() )
   RETURN
