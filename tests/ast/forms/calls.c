#include "hbapiitm.h"

HB_FUNC( CEVALNAME )
{
   HB_EVALINFO info;
   PHB_ITEM result;
   hb_evalNew( &info, hb_itemNew( hb_param( 1, HB_IT_STRING ) ) );
   hb_evalPutParam( &info, hb_itemNew( hb_param( 2, HB_IT_NUMERIC ) ) );
   result = hb_evalLaunch( &info );
   hb_evalRelease( &info );
   if( result )
      hb_itemReturnRelease( result );
}

HB_FUNC( CITEMNAME )
{
   PHB_ITEM result = hb_itemDoC( hb_parc( 1 ), 1, hb_param( 2, HB_IT_NUMERIC ) );
   if( result )
      hb_itemReturnRelease( result );
}
