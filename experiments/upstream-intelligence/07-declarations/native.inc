#include "native.h"

static FILE * up07_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP07_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

static void up07_hex( const char * name )
{
   while( name && *name )
      fprintf( up07_stream(), "%02x", ( unsigned char ) *name++ );
}

void up07_lex( unsigned long sequence, int token, const char * name, HB_BOOL ordinary )
{
   fprintf( up07_stream(), "lex\t%lu\t%d\t%d\t", sequence, token, ordinary );
   up07_hex( name );
   fputc( '\n', up07_stream() );
}

static unsigned long up07_add( const char * name, HB_SYMBOLSCOPE scope,
                                int type, unsigned long sequence, HB_BOOL from_parser )
{
   static unsigned long id;
   fprintf( up07_stream(), "add\t%lu\t%lu\t%d\t%u\t%d\t",
            ++id, sequence, from_parser, ( unsigned ) scope, type );
   up07_hex( name );
   fputc( '\n', up07_stream() );
   return id;
}

static unsigned long up07_attempt( PHB_HFUNC func, unsigned long add, const char * site,
                                    HB_BOOL errors )
{
   static unsigned long id;
   fprintf( up07_stream(), "attempt\t%lu\t%lu\t%s\t%d\t%u\t%d\t",
            ++id, add, site, errors, ( unsigned ) func->cScope, func->funFlags );
   up07_hex( func->szName );
   fputc( '\n', up07_stream() );
   return id;
}

static void up07_result( unsigned long id, PHB_HSYMBOL symbol )
{
   fprintf( up07_stream(), "result\t%lu\t%d\t%u\t", id, symbol != NULL,
            symbol ? ( unsigned ) symbol->cScope : 0 );
   up07_hex( symbol ? symbol->szName : NULL );
   fputc( '\n', up07_stream() );
}
