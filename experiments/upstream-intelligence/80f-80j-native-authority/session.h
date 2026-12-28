/* Private ST only. Addresses are transient storage identifiers. */
#include <stdio.h>
#include <stdlib.h>
#ifdef HB_MT_VM
#error ST only
#endif
static unsigned long operations, sequence, frames, path[ 256 ];
static unsigned depth;
static const char * session, * product;

static void prefix12( void )
{
   fprintf( stderr, "v1 %s %s %lu %lu ", session, product, ++sequence, path[ depth ] );
}
#define EVENT( ... ) do { prefix12(); fprintf( stderr, __VA_ARGS__ ); fputc( '\n', stderr ); } while( 0 )
static void finish12( void )
{
   EVENT( "end %u", depth );
}
static void __attribute__((constructor)) begin12( void )
{
   session = getenv( "SESSION" );
   product = getenv( "PRODUCT" );
   if( ! session || ! product || atexit( finish12 ) )
      abort();
   EVENT( "start ST" );
}
static void enterFrame( PHB_ITEM sym, PHB_STACK_STATE state )
{
   if( ++depth >= 256 )
      abort();
   path[ depth ] = ++frames;
   EVENT( "enter %lu %p %ld %u %s %p", path[ depth - 1 ], ( void * ) state,
          ( long ) hb_stackBaseOffset(), sym->item.asSymbol.paramcnt,
          sym->item.asSymbol.value->szName, ( void * ) sym->item.asSymbol.value->value.pFunPtr );
}
static void leaveFrame( PHB_STACK_STATE state )
{
   if( ! depth )
      abort();
   EVENT( "leave %p %ld", ( void * ) state, ( long ) hb_stackTopOffset() );
   --depth;
}

#include "hbapiitm.h"
static void copyLocal12( int index, PHB_ITEM local, PHB_ITEM dest, PHB_ITEM source )
{
   hb_itemCopy( dest, source );
   EVENT( "read %d %p %p %p", index, ( void * ) local, ( void * ) source, ( void * ) dest );
}
