#pragma ALLOWDYNAMIC(ON)
#include "hbclass.ch"

CREATE CLASS DispatchText
   METHOD Eval( n ) INLINE Do( Self, n )
ENDCLASS

PROCEDURE EnableText()
   ASSOCIATE CLASS DispatchText WITH TYPE CHARACTER
   RETURN

FUNCTION FromText( cExpr )
   RETURN hb_macroBlock( cExpr )

FUNCTION ByName( cName )
   RETURN __dynsN2Sym( cName )
