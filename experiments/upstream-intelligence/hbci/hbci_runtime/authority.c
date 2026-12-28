/* A spelling projection only. The caller never assigns a lexical category
 * to source text. The input buffer belongs to Python, not to the PP. */
#include "hbpp.h"

void hbci_keyword( char * buffer )
{
   HB_PP_TOKEN word = { 0 };
   word.value = buffer;
   word.len = strlen( buffer );
   word.type = HB_PP_TOKEN_KEYWORD | HB_PP_TOKEN_STATIC;
   hb_pp_tokenUpper( &word );
   memcpy( buffer, word.value, word.len );
   buffer[ word.len ] = '\0';
   if( HB_PP_TOKEN_ALLOC( word.type ) )
      hb_xfree( HB_UNCONST( word.value ) );
}
