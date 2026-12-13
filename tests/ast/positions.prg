PROCEDURE Main()
   LOCAL nValue, cKey := "cActual"
   PRIVATE cActual := "live"
   nValue := 7
   Adjust( @nValue )
   OutStd( nValue, nValue, Eval( {|| nValue } ), &cKey., hb_eol() )
   RETURN

STATIC PROCEDURE Adjust( nValue )
   nValue := nValue + 2
   RETURN
