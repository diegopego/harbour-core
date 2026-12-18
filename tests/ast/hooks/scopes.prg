#include "scopes.ch"

STATIC nFile := 1

FUNCTION FirstScope( nValue )
   PREPARE nValue
   LOCAL bOne := {| nValue | nShared + nValue }
   LOCAL bTwo := {| nValue | nShared + nValue }
   STATIC nSaved := 0
   nSaved := nFile
   BUMP
   RETURN { bOne, bTwo, nShared, nValue }

FUNCTION SecondScope( nValue )
   PREPARE nValue
   STATIC nSaved := 0
   nSaved := nFile
   BUMP
   RETURN nShared
