#include "services.ch"

PROCEDURE Main()
   LOCAL nUnits := 7
   OutStd( RunService( PRICE_KEY, nUnits ), RunService( FORMULA_KEY, nUnits ), ;
           RunService( DISCOUNT_KEY, nUnits ), ValType( RunService( "ApiPrice", nUnits ) ), hb_eol() )
   RETURN
