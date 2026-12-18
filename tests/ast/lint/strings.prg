// Run with hbmk2 strings.prg -gtstd. Keep operands as function parameters.
PROCEDURE Main()
   SET EXACT OFF
   CheckPair( "ABC", "AB", .T., .F. )
   CheckPair( "AB", "ABC", .F., .F. )
   CheckPair( "AB ", "AB", .T., .F. )
   CheckPair( "AB", "AB ", .F., .F. )
   CheckPair( "AB", "AB", .T., .T. )
   CheckPair( "AB", "", .T., .F. )
   SET EXACT ON
   CheckPair( "ABC", "AB", .F., .F. )
   CheckPair( "AB", "ABC", .F., .F. )
   CheckPair( "AB ", "AB", .T., .F. )
   CheckPair( "AB", "AB ", .T., .F. )
   CheckPair( "AB", "AB", .T., .T. )
   CheckPair( "AB", "", .F., .F. )
   RETURN

STATIC PROCEDURE CheckPair( a, b, same, exact )
   LOCAL results := { a = b, a != b, a <> b, a # b, a == b, !( a == b ) }
   LOCAL expected := { same, ! same, ! same, ! same, exact, ! exact }
   OutStd( hb_jsonEncode( { a, b, results } ) + hb_eol() )
   IF !( hb_jsonEncode( results ) == hb_jsonEncode( expected ) )
      ErrorLevel( 1 )
   ENDIF
   RETURN
