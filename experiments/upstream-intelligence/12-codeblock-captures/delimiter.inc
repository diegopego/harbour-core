/* Side table for direct opening braces, kept separate from the older
 * keyword/copy stream so its IDs and comparisons remain intact. */
typedef struct UP12_BRACE
{
   PHB_PP_TOKEN token;
   char * file;
   long offset;
   unsigned long id;
   struct UP12_BRACE * next;
} UP12_BRACE;

static UP12_BRACE * up12_braces;
static unsigned long up12_brace_id;

static UP12_BRACE ** up12_brace_slot( PHB_PP_TOKEN token )
{
   UP12_BRACE ** slot = &up12_braces;
   while( *slot && ( *slot )->token != token )
      slot = &( *slot )->next;
   return slot;
}

static void up12_brace_new( PHB_PP_TOKEN token, const char * file, long offset )
{
   UP12_BRACE ** slot = up12_brace_slot( token );
   if( *slot )
      abort();
   *slot = ( UP12_BRACE * ) hb_xgrab( sizeof( UP12_BRACE ) );
   ( *slot )->token = token;
   ( *slot )->file = hb_strdup( file );
   ( *slot )->offset = offset;
   ( *slot )->id = ++up12_brace_id;
   ( *slot )->next = NULL;
}

static void up12_brace_end( PHB_PP_TOKEN token )
{
   UP12_BRACE ** slot = up12_brace_slot( token );
   UP12_BRACE * brace = *slot;
   if( brace )
   {
      *slot = brace->next;
      hb_xfree( brace->file );
      hb_xfree( brace );
   }
}

static void up12_brace_deliver( PHB_PP_TOKEN token, unsigned long sequence )
{
   const UP12_BRACE * brace = *up12_brace_slot( token );
   if( brace && HB_PP_TOKEN_TYPE( token->type ) == HB_PP_TOKEN_LEFT_CB )
   {
      static FILE * stream;
      if( ! stream )
      {
         const char * path = getenv( "UP12_BRACES" );
         stream = path ? fopen( path, "wb" ) : NULL;
         if( ! stream )
            exit( EXIT_FAILURE );
      }
      fprintf( stream, "%lu\t%lu\t%s\t%ld\n", sequence, brace->id, brace->file, brace->offset );
   }
}
