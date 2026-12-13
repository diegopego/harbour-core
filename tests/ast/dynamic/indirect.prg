PROCEDURE Main()
   LOCAL n := 0, h
   PUBLIC b
   m->b := {|| n += 1 }
   OutStd( Type( "Eval(b)" ), n, hb_eol() )
   OutStd( Type( "DoubleIt(7)" ), n, hb_eol() )
   h := hb_threadStart( 0, "DoubleIt", 7 )
   hb_threadJoin( h, @n )
   OutStd( n, hb_eol() )
   OutStd( hb_hrbRun( hb_compileFromBuf( "FUNCTION Entry()" + hb_eol() + ;
      " RETURN DoubleIt(7)", "harbour", "-n", "-q0" ) ), hb_eol() )
   RETURN

FUNCTION DoubleIt( n )
   RETURN n * 2
