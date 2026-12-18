#include "vendor/api.ch"
#include "business.ch"

FUNCTION BeforeMigration( a, b )
   LOCAL lState
   lState = LIB_ACTIVE( a )
   RETURN { a = b, a != b, a # b, a <> b, a == b, ;
      LIB_TEST( a == b ), LOCAL_ACTIVE( b ), lState }
