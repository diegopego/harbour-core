/* Behaviour of ordinary Harbour values. No proposed syntax required. */
#include "hbhash.ch"

PROCEDURE Main()
   LOCAL a := { 1 }, h := { "n" => 1 }
   LOCAL aAlias := a, hAlias := h
   LOCAL shared := { 1 }, graph := { shared, { "x" => shared } }
   LOCAL copy, cycle := { NIL, 1 }, source := { 1 }
   LOCAL callbacks := { {|| source[ 1 ] := 8 } }
   LOCAL cache := {=>}, n

   Change( a, h )
   Verify( "elements", a[ 1 ] == 2 .AND. h[ "n" ] == 2 )
   Replace( a, h )
   Verify( "ordinary parameter", a[ 1 ] == 2 .AND. h[ "n" ] == 2 )
   Replace( @a, @h )
   Verify( "by reference", a[ 1 ] == 3 .AND. h[ "n" ] == 3 )
   Verify( "previous aliases", aAlias[ 1 ] == 2 .AND. hAlias[ "n" ] == 2 )

   copy := AClone( graph )
   copy[ 2 ][ "x" ][ 1 ] := 9
   Verify( "nested clone", shared[ 1 ] == 1 .AND. copy[ 1 ][ 1 ] == 9 )
   cycle[ 1 ] := cycle
   copy := AClone( cycle )
   copy[ 1 ][ 2 ] := 7
   Verify( "cycle", cycle[ 2 ] == 1 .AND. copy[ 2 ] == 7 )
   copy := AClone( callbacks )
   Eval( copy[ 1 ] )
   Verify( "captured state", source[ 1 ] == 8 )

   hb_HAutoAdd( cache, HB_HAUTOADD_ACCESS, 99 )
   Verify( "empty hash", Len( cache ) == 0 )
   n := cache[ "missing" ]
   Verify( "read inserts key", n == 99 .AND. Len( cache ) == 1 )
   RETURN

STATIC PROCEDURE Change( a, h )
   a[ 1 ] := 2
   h[ "n" ] := 2
   RETURN

STATIC PROCEDURE Replace( a, h )
   a := { 3 }
   h := { "n" => 3 }
   Verify( "replacement inside function", a[ 1 ] == 3 .AND. h[ "n" ] == 3 )
   RETURN

STATIC PROCEDURE Verify( label, ok )
   IF ! ok
      OutStd( "FAIL " + label + hb_eol() )
      ErrorLevel( 1 )
      QUIT
   ENDIF
   OutStd( "OK " + label + hb_eol() )
   RETURN
