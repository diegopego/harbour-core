#define VIA_NATIVE Embedded()

FUNCTION Probe()
   RETURN VIA_NATIVE

#pragma BEGINDUMP
#include "hbapi.h"
HB_FUNC_STATIC( EMBEDDED ) { hb_retni( 7 ); }
#pragma ENDDUMP
