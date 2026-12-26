FUNCTION InlineCaller()
   RETURN InlineProbe()

#pragma BEGINDUMP
#include "hbapi.h"
HB_FUNC( INLINEPROBE )
{
   hb_retni( 17 );
}
#pragma ENDDUMP
