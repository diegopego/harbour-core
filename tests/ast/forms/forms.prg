#include "forms.ch"

PROCEDURE Main()
   LOCAL nSeed := 7, bCalc := {|x| Twice( x ) }, bMake := {|| bCalc }
   LOCAL aHandlers := { bCalc }, hHandlers := { "K" => bCalc }
   LOCAL cFn := "Twice", cCode := "Twice(7)", cKey := "value"
   LOCAL aCodes := { cCode }, o := ErrorNew(), cMsg := "GenCode"
   LOCAL aGrid := { { 1, 2 }, { 3, 4 } }, n := 1, bCapture := {|| nSeed }
   LOCAL cArea := "QA", cField := "AMOUNT"
   PRIVATE Twice := 99
   PRIVATE value := 10, value1 := 11, cRoot := "value", cSuffix := "1"
   PRIVATE cList := "2,3", cIndex := "2,1", cArray := "items", items := { 6, 7 }
   PRIVATE cCreate := "lateVar", cPub := "globalVar"
   PRIVATE &cCreate := 31
   PUBLIC &cPub

   Show( "literal", Eval( {|x| Twice( x ) }, nSeed ) )
   Show( "stored", Eval( bCalc, nSeed ) )
   TryByRef( bCalc )
   Show( "message", bCalc:Eval( 7 ) )
   Show( "symbol", Eval( @Twice(), 7 ) )
   Show( "symbol-exec", ( @Twice() ):Exec( 7 ) )
   Show( "array", Eval( aHandlers[ 1 ], 7 ) )
   Show( "hash", Eval( hHandlers[ "K" ], 7 ) )
   Show( "nested", Eval( Eval( bMake ), 7 ) )
   Show( "capture", Eval( bCapture ) )
   Show( "shadow", Eval( {|nSeed| nSeed }, 5 ) )
   Show( "ref", Eval( {|x| x += 2 }, @n ) )
   Show( "after-ref", n )
   Show( "missing", Eval( {|x,y| ValType( y ) }, 1 ) )
   Show( "extra", Eval( {|x| x }, 2, 3 ) )
   Show( "last", Eval( {|| n++, n * 2 } ) )
   Show( "forward", Forward( bCalc, 7 ) )
   AEval( { 1, 2 }, {|x| n += x } )
   Show( "aeval", n )
   hb_HEval( hHandlers, {|k,b| Show( "heval", k + hb_ntos( Eval( b, 7 ) ) ) } )
   RUN DIRECT Twice WITH 7
   RUN TEXT Twice WITH 7
   RUN BLOCK Twice( nSeed )
   Show( "c-eval", CEvalName( "Twice", 7 ) )
   Show( "c-item", CItemName( "Twice", 7 ) )

   Show( "simple", &cKey )
   Show( "dot", &cKey. )
   Show( "expression", &( cCode ) )
   Show( "array-code", &( aCodes[ 1 ] ) )
   Show( "suffix", &cRoot.1 )
   Show( "prefix", value&cSuffix )
   Show( "joined", &cRoot&cSuffix )
   Show( "string", "&cRoot.1" )
   Show( "macro-index", &cArray.[ 2 ] )
   Show( "private", m->lateVar )
   m->globalVar := 32
   Show( "public", m->globalVar )
   &cKey := 12
   Show( "write", m->value )
   &( cKey ) += 2
   Show( "compound", m->value )
   &cKey++
   Show( "post", m->value )
   Bump( @&cKey )
   Show( "byref", m->value )
   m->&cKey := 17
   Show( "memvar", MEMVAR->&( cKey ) )
   Show( "read-name", &cFn )
   Show( "call", &cFn.( 7 ) )
   Show( "call-expr", &( "Twi" + "ce" )( 7 ) )
   DO &cFn WITH 7
   Show( "list", CountArgs( &cList ) )
   Show( "array-list", Len( { &cList } ) )
   aCodes := { &cList }
   Show( "array-temp", Len( aCodes ) )
   aCodes := { 0, &cList, 4 }
   Show( "array-built", Len( aCodes ) )
   Show( "paren", ( &cList ) )
   Show( "index-list", aGrid[ &cIndex ] )
   o:&cMsg := 22
   Show( "property", o:&( cMsg ) )
   WITH OBJECT o
      :&cMsg++
   END WITH
   Show( "with", o:GenCode )
   Show( "method", o:&cMsg.() )
   dbCreate( "qa", { { "AMOUNT", "N", 5, 0 } }, "DBFNTX", .T., "QA" )
   dbAppend()
   QA->&cField := 41
   Show( "field", QA->&( cField ) )
   Show( "area", &cArea.->AMOUNT )
   Show( "both", &cArea.->&cField )
   Show( "area-expr", &( cArea )->( AMOUNT + 1 ) )
   dbEval( {|| n += QA->AMOUNT } )
   Show( "dbeval", n )
   dbCloseAll()
   RETURN

FUNCTION Twice( x )
   RETURN x * 2

STATIC PROCEDURE Bump( x )
   ++x
   RETURN

STATIC FUNCTION Forward( b, ... )
   RETURN Eval( b, ... )

STATIC FUNCTION CountArgs( ... )
   RETURN PCount()

STATIC PROCEDURE Show( cTag, x )
   OutStd( cTag + "=" + LTrim( hb_ValToStr( x ) ) + hb_eol() )
   RETURN

STATIC PROCEDURE TryByRef( bCalc )
   LOCAL e
   BEGIN SEQUENCE WITH {|err| Break( err ) }
      Show( "at-block", Eval( @bCalc, 7 ) )
   RECOVER USING e
      Show( "at-block-error", e:subCode )
   END SEQUENCE
   RETURN
