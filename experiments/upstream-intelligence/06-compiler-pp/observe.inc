/* Registro lateral para as invocações de arquivo único deste teste. */
static FILE * up06_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP06_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

static void up06_hex( const char * value, HB_SIZE length )
{
   FILE * stream = up06_stream();
   HB_SIZE i;
   for( i = 0; i < length; ++i )
      fprintf( stream, "%02x", ( unsigned char ) value[ i ] );
}

static void up06_file( const char * event, const char * path )
{
   fprintf( up06_stream(), "%s\t", event );
   up06_hex( path, strlen( path ) );
   fputc( '\n', up06_stream() );
}

static void up06_return( PHB_PP_TOKEN token )
{
   if( token )
   {
      fprintf( up06_stream(), "return\t%u\t", HB_PP_TOKEN_TYPE( token->type ) );
      up06_hex( token->value, token->len );
      fputc( '\n', up06_stream() );
   }
   else
      fputs( "null\n", up06_stream() );
}
