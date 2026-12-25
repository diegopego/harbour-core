/* Observador para um processo, um estado ativo, sem threads.
 * As chaves existem apenas enquanto os tokens estão vivos. */
#include <stdlib.h>

struct up03_token
{
   PHB_PP_TOKEN token;
   unsigned long id;
   struct up03_token *next;
};

static struct up03_token *up03_live;
static unsigned long up03_next_id, up03_expansion, up03_occurrence;
static HB_PTRUINT up03_last_end;
static FILE *up03_stream;

static FILE *up03_events( void )
{
   if( ! up03_stream )
   {
      const char *path = getenv( "UP03_EVENTS" );
      up03_stream = path ? fopen( path, "wb" ) : NULL;
      if( ! up03_stream )
         exit( EXIT_FAILURE );
   }
   return up03_stream;
}

static struct up03_token **up03_find( PHB_PP_TOKEN token )
{
   struct up03_token **slot = &up03_live;

   while( *slot && ( *slot )->token != token )
      slot = &( *slot )->next;
   return slot;
}

static unsigned long up03_id( PHB_PP_TOKEN token )
{
   struct up03_token **slot = up03_find( token );

   if( ! *slot )
   {
      struct up03_token *item = malloc( sizeof( *item ) );
      if( ! item )
         exit( EXIT_FAILURE );
      item->token = token;
      item->id = ++up03_next_id;
      item->next = up03_live;
      up03_live = item;
      if( ( HB_PTRUINT ) token == up03_last_end )
         fprintf( up03_events(), "reuse\t%lu\n", item->id );
      return item->id;
   }
   return ( *slot )->id;
}

static void up03_end( PHB_PP_TOKEN token, const char *reason )
{
   struct up03_token **slot = up03_find( token );
   struct up03_token *item = *slot;

   if( item )
   {
      *slot = item->next;
      if( reason[ 0 ] == 'f' )
         up03_last_end = ( HB_PTRUINT ) token;
      fprintf( up03_events(), "%s\t%lu\n", reason, item->id );
      free( item );
   }
}

static void up03_copy( PHB_PP_TOKEN source, PHB_PP_TOKEN copy,
                       PHB_PP_TOKEN marker, unsigned match )
{
   unsigned long from = up03_id( source );
   unsigned long to = up03_id( copy );

   HB_SIZE i;
   FILE *events = up03_events();

   fprintf( events, "copy\t%lu\t%u\t%lu\t%u\t%lu\t%lu\t",
            up03_expansion, marker->index, up03_occurrence, match, from, to );
   for( i = 0; i < marker->len; ++i )
      fprintf( events, "%02x", ( unsigned char ) marker->value[ i ] );
   fputc( '\n', events );
}

#ifdef UP03_PHYSICAL
static long up03_line_start = -1;

static void up03_physical( PHB_PP_TOKEN token, const char *file,
                           long start, HB_SIZE length )
{
   fprintf( up03_events(), "physical\t%lu\t%s\t%ld\t%ld\n",
            up03_id( token ), file, start, start + ( long ) length );
}
#endif

#ifdef UP03_OUTPUT
static void up03_output( PHB_PP_TOKEN token )
{
   static unsigned long sequence;
   struct up03_token *item = *up03_find( token );

   fprintf( up03_events(), "output\t%lu\t%lu\n",
            ++sequence, item ? item->id : 0 );
}
#endif
