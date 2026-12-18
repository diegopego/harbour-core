#define PM_EXPLICIT_FIELDS
#include "storage.ch"
RECORD Unit( valor )
UNION A = First( a, b, c ), EmptyTag
UNION B = First( a, b, c ), EmptyTag
STORAGE Unit AS Un
STORAGE Unit valor AS v
STORAGE A AS OldA
STORAGE A First AS FirstOld
STORAGE A First a AS qa
STORAGE A First b AS qb
STORAGE A First c AS qc
STORAGE B First b AS otherB
PROCEDURE Main()
   LOCAL x := NOVO A First( 1, 2, 3 )
   LOCAL y := NOVO B First( 4, 5, 6 )
   LOCAL z := NOVO Unit( 7 )
   MATCH x AS A
   RAMO First( x1, x2, x3 )
      OutStd( x[ "tipo" ], CAMPO( x1 ), CAMPO( x2 ), CAMPO( x3 ), hb_eol() )
   RAMO EmptyTag
   END MATCH
   OutStd( y[ "tipo" ], y[ "otherB" ], z[ "tipo" ], z[ "v" ], hb_eol() )
   RETURN
