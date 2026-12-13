PROCEDURE Main()
   LOCAL e, b, cFn := "Twice"
   PRIVATE cArgs := "2,3", cName := "Twice"
   BEGIN SEQUENCE WITH {|err| Break( err ) }
      OutStd( Pairs( &cArgs ), hb_eol() )
   RECOVER USING e
      OutStd( e:subCode, hb_eol() )
   END SEQUENCE
   OutStd( &( cFn )( 7 ), hb_eol() )
   b := hb_macroBlock( '&( cName )( 7 )' )
   OutStd( ValType( b ), hb_eol() )
   b := hb_macroBlock( '&cName.( 7 )' )
   OutStd( ValType( b ), hb_eol() )
   IF HB_ISBLOCK( b )
      OutStd( Eval( b ), hb_eol() )
   ENDIF
   RETURN
FUNCTION Twice( x )
   RETURN x * 2
STATIC FUNCTION Pairs( ... )
   RETURN PCount()
