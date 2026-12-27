#include "hbclass.ch"

CREATE CLASS Parcel
   VAR item INIT 0
ENDCLASS

PROCEDURE Shared()
   LOCAL a := Factory()
   LOCAL b := Factory()
   LOCAL aliasA := a
   LOCAL copyA := AClone( a )
   LOCAL h := { "k" => 1 }
   LOCAL other := h
   LOCAL o := Parcel():New()
   LOCAL aliasO := o
   Touch( aliasA, 1 )
   other[ "k" ] := 8
   aliasO:item := 7
   ? a[ 1, 1 ], b[ 1, 1 ], copyA[ 1, 1 ], h[ "k" ], o:item
   RETURN

STATIC FUNCTION Factory()
   RETURN { { 1 } }

STATIC PROCEDURE Touch( t, i )
   t[ i, 1 ] := 9
   t := {}
   RETURN

FUNCTION UnknownAlias( a, b, i, flag )
   LOCAL chosen := a
   IF flag
      chosen := b
   ENDIF
   chosen[ i ] := 3
   RETURN chosen
