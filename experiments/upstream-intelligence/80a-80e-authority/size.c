/* Characterization only. No instruction is executed. */
#include "hbcomp.h"
#include "hbpcode.h"

int main( void )
{
   HB_HFUNC fn = { 0 };
   HB_BYTE code[ 4 ] = { 0 };
   fn.pCode = code;
   fn.nPCodePos = sizeof( code );
   code[ 0 ] = HB_P_FUNCTIONSHORT;
   printf( "FUNCTIONSHORT %ld\n", ( long ) hb_compPCodeSize( &fn, 0 ) );
   code[ 1 ] = 7;
   printf( "FUNCTIONSHORT argc=7 %ld\n", ( long ) hb_compPCodeSize( &fn, 0 ) );
   code[ 0 ] = HB_P_DOSHORT;
   printf( "DOSHORT %ld\n", ( long ) hb_compPCodeSize( &fn, 0 ) );
   return 0;
}
