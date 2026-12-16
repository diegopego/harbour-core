PROCEDURE Main()
   LOCAL n, row, a, b, h, k, names := { "assignment", "copy", "clone" }
   FOR n := 1 TO 3
      row := { "qty" => 1 }
      a := { row, row, 10 }
      b := iif( n == 1, a, iif( n == 2, ACopy( a, Array( 3 ) ), AClone( a ) ) )
      b[ 3 ] := 20
      b[ 1 ][ "qty" ] := 2
      OutStd( names[ n ] + " array " + hb_ValToExp( { a[ 3 ], a[ 1 ][ "qty" ], b[ 3 ], b[ 2 ][ "qty" ] } ) + hb_eol() )
      row := { 1 }
      h := { "A" => row, "B" => row, "N" => 10 }
      hb_HCaseMatch( h, .F. )
      k := iif( n == 1, h, iif( n == 2, hb_HCopy( h, {=>} ), hb_HClone( h ) ) )
      k[ "N" ] := 20
      k[ "A" ][ 1 ] := 2
      OutStd( names[ n ] + " hash " + hb_ValToExp( { h[ "N" ], h[ "A" ][ 1 ], k[ "N" ], k[ "B" ][ 1 ], hb_HHasKey( k, "a" ) } ) + hb_eol() )
   NEXT
   RETURN
