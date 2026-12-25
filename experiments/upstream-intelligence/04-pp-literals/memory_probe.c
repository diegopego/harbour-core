/* Reuse the public client, changing only the input method in this build. */
#include "hbpp.h"
#include <string.h>

static HB_BOOL up04_inBuffer( PHB_PP_STATE pp, const char * text,
                              HB_BOOL search, FILE * file, HB_BOOL error )
{
   HB_SYMBOL_UNUSED( search );
   HB_SYMBOL_UNUSED( file );
   HB_SYMBOL_UNUSED( error );

   return hb_pp_inBuffer( pp, NULL, text, strlen( text ), 0 );
}

#define hb_pp_inFile up04_inBuffer
#include "../02-pp-origin/probe.c"
