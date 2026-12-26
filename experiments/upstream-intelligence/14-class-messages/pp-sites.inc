/* A separate stream leaves the inherited PP IDs and event sequence intact. */
typedef struct UP14_TOKEN
{
   struct UP14_TOKEN * next;
   PHB_PP_TOKEN token;
   char * path;
   long offset;
   unsigned long source;
} UP14_TOKEN;

static UP14_TOKEN * up14_tokens;

static UP14_TOKEN ** up14_token_slot( PHB_PP_TOKEN token )
{
   UP14_TOKEN ** slot = &up14_tokens;
   while( *slot && ( *slot )->token != token )
      slot = &( *slot )->next;
   return slot;
}

static void up14_token_mark( PHB_PP_TOKEN token, const char * path, long offset, unsigned long source )
{
   UP14_TOKEN * entry = ( UP14_TOKEN * ) malloc( sizeof( *entry ) );
   if( ! entry || *up14_token_slot( token ) )
      exit( EXIT_FAILURE );
   entry->next = up14_tokens;
   entry->token = token;
   entry->path = path ? hb_strdup( path ) : NULL;
   entry->offset = offset;
   entry->source = source;
   up14_tokens = entry;
}

static void up14_token_end( PHB_PP_TOKEN token )
{
   UP14_TOKEN ** slot = up14_token_slot( token );
   UP14_TOKEN * entry = *slot;
   if( entry )
   {
      *slot = entry->next;
      if( entry->path )
         hb_xfree( entry->path );
      free( entry );
   }
}

static void up14_token_copy( PHB_PP_TOKEN target, PHB_PP_TOKEN source )
{
   UP14_TOKEN * entry = *up14_token_slot( source );
   if( entry )
      up14_token_mark( target, entry->path, entry->offset, entry->source );
}

static void up14_stringify( PHB_PP_TOKEN target, PHB_PP_TOKEN source )
{
   struct up03_token * entry = *up03_find( source );
   if( entry && source->len == target->len &&
       memcmp( source->value, target->value, target->len ) == 0 )
      up14_token_mark( target, NULL, 0, entry->id );
}

static void up14_token_deliver( PHB_PP_TOKEN token, unsigned long sequence )
{
   UP14_TOKEN * entry = *up14_token_slot( token );
   static FILE * stream;
   if( ! entry )
      return;
   if( ! stream )
   {
      const char * path = getenv( "UP14_PP" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   if( entry->path )
      fprintf( stream, "colon\t%lu\t%s\t%ld\n", sequence, entry->path, entry->offset );
   else
      fprintf( stream, "string\t%lu\t%lu\n", sequence, entry->source );
}
