PROCEDURE Main()
   LOCAL n := 2
   LOCAL b := {|x| x * n }
   OutStd( Invoke( b ), hb_eol() )
   n := 3
   OutStd( Invoke( b ), hb_eol() )
   OutStd( Invoke( FromText( "DoubleIt(7)" ) ), hb_eol() )
   OutStd( Invoke( ByName( "DoubleIt" ) ), hb_eol() )
   EnableText()
   OutStd( Invoke( "DoubleIt" ), hb_eol() )
   OutStd( Eval( "DoubleIt", 7 ), hb_eol() )
   TryRef()
   RETURN

STATIC FUNCTION Invoke( x )
   RETURN Eval( x, 7 )

FUNCTION DoubleIt( n )
   RETURN n * 2

STATIC PROCEDURE TryRef()
   LOCAL oErr
   BEGIN SEQUENCE WITH {|e| Break( e ) }
      OutStd( Eval( @Eval(), "DoubleIt", 7 ), hb_eol() )
   RECOVER USING oErr
      OutStd( oErr:subCode, hb_eol() )
   END SEQUENCE
   RETURN
