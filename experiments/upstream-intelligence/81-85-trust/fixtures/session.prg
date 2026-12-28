REQUEST DBFNTX
MEMVAR trustPrivate

PROCEDURE Main()
   LOCAL aShared := { 1 }, bReturned, cBefore, cHrb
   LOCAL hRows := { => }

   PRIVATE trustPrivate := "outer"

   dbCreate( "first.dbf", { { "SAMPLE", "N", 5, 0 } }, "DBFNTX", .T., "FIRST" )
   dbAppend()
   FieldPut( 1, 17 )
   hRows[ "field" ] := ReadBoundary( "SAMPLE" )
   hRows[ "missing_field" ] := ReadBoundary( "MISSING" )
   cHrb := MakeBoundary()
   hRows[ "hrb_bytes" ] := iif( HB_ISSTRING( cHrb ), Len( cHrb ), 0 )
   IF HB_ISSTRING( cHrb )
      hb_MemoWrit( "generated.hrb", cHrb )
   ENDIF
   hRows[ "header" ] := HeaderBoundary()
   hRows[ "macro" ] := MacroBoundary()
   hRows[ "client_header" ] := ConsumerBoundary()
   hRows[ "checked_valid" ] := CheckedConvert( 7 )
   hRows[ "checked_invalid" ] := CheckedConvert( "bad" )
   hRows[ "assumed_valid" ] := AssumedNumber( 7 )
   hRows[ "assumed_counterexample" ] := AssumedNumber( "bad" )
   dbCreate( "second.dbf", { { "SAMPLE", "N", 5, 0 } }, "DBFNTX", .T., "SECOND" )
   dbSelectArea( "FIRST" )
   cBefore := Alias()
   hRows[ "area_before" ] := cBefore
   hRows[ "interface_return" ] := AreaBoundary()
   hRows[ "area_after" ] := Alias()
   RefBoundary( @aShared )
   hRows[ "shared_after" ] := aShared[ 1 ]
   bReturned := PrivateBoundary()
   hRows[ "closure_after_return" ] := Eval( bReturned )
   dbCloseAll()
   OutStd( hb_jsonEncode( hRows ) + hb_eol() )
   RETURN

STATIC FUNCTION CheckedConvert( xValue )
   IF ! HB_ISNUMERIC( xValue )
      RETURN NIL
   ENDIF
   RETURN Str( xValue, 2 )

STATIC FUNCTION AssumedNumber( xValue )
   // D-number-1 claims a numeric result for any value.
   RETURN xValue

STATIC PROCEDURE RefBoundary( aShared )
   aShared[ 1 ] := 2
   aShared := { aShared[ 1 ] + 1 }
   RETURN

STATIC FUNCTION PrivateBoundary()
   PRIVATE trustPrivate := "captured from PRIVATE"
   RETURN MakeBlock( trustPrivate )

STATIC FUNCTION MakeBlock( cCaptured )
   RETURN { || { cCaptured, trustPrivate } }

STATIC FUNCTION AreaBoundary()
   dbSelectArea( "SECOND" )
   RETURN 1
