/* Stable entry point shared with the legacy dispatcher. */
FUNCTION ApiPrice( nUnits )
   RETURN NetPrice( nUnits )

STATIC FUNCTION NetPrice( nUnits )
   LOCAL nRate := 2
   RETURN nUnits * nRate
