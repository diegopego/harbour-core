#include "hbhash.ch"
PROCEDURE Main()
   LOCAL a := { { "n" => 1 }, 0 }, b := Array( 2 ), deep
   LOCAL h := { "a" => { 1 } }, k := { "keep" => 9 }, merged := {=>}
   LOCAL values, defaults, overlap := { 1, 2, 3, 4 }, filtered := {=>}
   LOCAL obj := ErrorNew(), nested
   ACopy( a, b )
   b[ 1 ][ "n" ] := 2
   b[ 2 ] := 3
   Check( "ACopy", a[ 1 ][ "n" ] == 2 .AND. a[ 2 ] == 0 )
   deep := AClone( a )
   deep[ 1 ][ "n" ] := 4
   Check( "AClone", a[ 1 ][ "n" ] == 2 )
   hb_HCopy( h, k )
   k[ "a" ][ 1 ] := 2
   Check( "hb_HCopy", h[ "a" ][ 1 ] == 2 .AND. k[ "keep" ] == 9 )
   deep := hb_HClone( h )
   deep[ "a" ][ 1 ] := 3
   Check( "hb_HClone", h[ "a" ][ 1 ] == 2 )
   hb_HMerge( merged, h )
   merged[ "a" ][ 1 ] := 4
   Check( "hb_HMerge", h[ "a" ][ 1 ] == 4 )
   values := hb_HValues( h )
   values[ 1 ][ 1 ] := 5
   Check( "hb_HValues", h[ "a" ][ 1 ] == 5 )
   ACopy( overlap, overlap, 1, 3, 2 )
   OutStd( "overlap=" + hb_ValToExp( overlap ) + hb_eol() )
   hb_HMerge( filtered, h, {| key, val | val[ 1 ] := 6, key == "skip" } )
   Check( "filter with side effect", Empty( filtered ) .AND. h[ "a" ][ 1 ] == 6 )
   hb_HAutoAdd( h, HB_HAUTOADD_ACCESS, { 10 } )
   deep := hb_HClone( h )
   defaults := hb_HDefault( deep )
   defaults[ 1 ] := 11
   OutStd( "source-default=" + hb_ntos( hb_HDefault( h )[ 1 ] ) + hb_eol() )
   OutStd( "source-new-key=" + hb_ntos( h[ "missing" ][ 1 ] ) + hb_eol() )
   hb_HDefault( deep, hb_HDefault( h ) )
   defaults := hb_HDefault( deep )
   defaults[ 1 ] := 12
   Check( "separate defaults", deep[ "fresh" ][ 1 ] == 12 .AND. h[ "fresh" ][ 1 ] == 11 )
   obj:Description := "source"
   nested := AClone( { obj } )
   nested[ 1 ]:Description := "array"
   Check( "object in array shared", obj:Description == "array" )
   nested := hb_HClone( { "obj" => obj } )
   nested[ "obj" ]:Description := "hash"
   Check( "object in hash shared", obj:Description == "hash" )
   RETURN

STATIC PROCEDURE Check( label, ok )
   OutStd( label + iif( ok, " OK", " FAIL" ) + hb_eol() )
   IF ! ok
      ErrorLevel( 1 )
      QUIT
   ENDIF
   RETURN
