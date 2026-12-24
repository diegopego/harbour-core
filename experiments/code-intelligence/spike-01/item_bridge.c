#include "hbapi.h"
#include "hbapiitm.h"
#include <string.h>

HB_FUNC( ITEMPROBE )
{
   PHB_ITEM a = hb_itemArrayNew( 1 );
   PHB_ITEM b = hb_itemNew( NULL );
   PHB_ITEM s = hb_itemPutC( NULL, "retained string buffer" );
   PHB_ITEM t = hb_itemNew( NULL );
   HB_BOOL ok;

   hb_itemCopy( b, a );
   hb_arraySetNI( a, 1, 71 );
   hb_itemRelease( a );
   hb_itemCopy( t, s );
   hb_itemRelease( s );
   ok = hb_arrayGetNI( b, 1 ) == 71 &&
        strcmp( hb_itemGetCPtr( t ), "retained string buffer" ) == 0;
   hb_itemRelease( t );
   hb_itemRelease( b );
   hb_retl( ok );
}
