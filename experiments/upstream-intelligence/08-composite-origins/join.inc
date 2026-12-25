/* Included after the Upstream 03 identity observer. */
static void up08_value( FILE * stream, PHB_PP_TOKEN token )
{
   HB_SIZE i;
   for( i = 0; i < token->len; ++i )
      fprintf( stream, "%02x", ( unsigned char ) token->value[ i ] );
}

static void up08_operands( PHB_PP_TOKEN left, PHB_PP_TOKEN right )
{
   unsigned long left_id = up03_id( left );
   unsigned long right_id = up03_id( right );
   FILE * stream = up03_events();

   fprintf( stream, "join-input\t%lu\t%lu\t", left_id, right_id );
   up08_value( stream, left );
   fputc( '\t', stream );
   up08_value( stream, right );
   fputc( '\n', stream );
}

static void up08_joined( PHB_PP_TOKEN token )
{
   unsigned long id = up03_id( token );
   FILE * stream = up03_events();

   fprintf( stream, "join-result\t%lu\t", id );
   up08_value( stream, token );
   fputc( '\n', stream );
}
