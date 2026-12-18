#include "business.ch"
#include "vendor/api.ch"

FUNCTION OperatorTest( a, b )
   LOCAL n, result
   result = a = b
   FOR n = 1 TO 2
      result := a != b
   NEXT
   FOR n := 1 TO 2
      result := a == b
   NEXT
   LOCAL_WRITE result FROM LIB_ACTIVE( a )
   RETURN result
