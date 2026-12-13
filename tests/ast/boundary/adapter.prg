#pragma ALLOWDYNAMIC(ON)
#include "services.ch"

/* Only fixed, trusted source is compiled. No caller-supplied code or names. */
FUNCTION RunService( cKey, nUnits )
   LOCAL cSource
   SWITCH cKey
   CASE PRICE_KEY
      RETURN Do( "ApiPrice", nUnits )
   CASE FORMULA_KEY
      cSource := "FUNCTION Entry( n )" + hb_eol() + "RETURN ApiPrice( n )"
      RETURN hb_hrbRun( hb_compileFromBuf( cSource, "harbour", "-n", "-q0" ), nUnits )
   ENDSWITCH
   RETURN NIL
