#include "hbapi.h"

static HB_LONG sentinel( void )
{
   return 151;
}

HB_FUNC( BRIDGEPROBE )
{
   hb_retnl( sentinel() );
}
