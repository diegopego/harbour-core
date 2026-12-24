/* Cliente da interface exportada de hbpp.h. Cada token é serializado
 * enquanto os dados do PP ainda são válidos. */
#include "hbpp.h"
#include "hbverbld.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Ponto de ligação do cliente autônomo, como src/main/harbour.c. */
HB_MAXINT hb_verRevision( void )
{
   return HB_VER_REVID;
}

static void bytes( const char * value, HB_SIZE len )
{
   HB_SIZE i;
   if( len == 0 )
      putchar( '-' );
   for( i = 0; i < len; ++i )
      printf( "%02x", ( unsigned char ) value[ i ] );
}

static void token( size_t seq, PHB_PP_STATE pp, const HB_PP_TOKEN * item )
{
   const char * file = hb_pp_fileName( pp );

   printf( "token\t%zu\t%u\t%u\t%zu\t%zu\t%u\t%d\t",
           seq, ( unsigned ) HB_PP_TOKEN_TYPE( item->type ),
           ( unsigned ) item->type, ( size_t ) item->len,
           ( size_t ) item->spaces, ( unsigned ) item->index, hb_pp_line( pp ) );
   if( file )
      bytes( file, strlen( file ) );
   else
      putchar( '-' );
   putchar( '\t' );
   bytes( item->value, item->len );
   putchar( '\n' );
}

static void included( void * cargo, const char * szFileName )
{
   HB_SYMBOL_UNUSED( cargo );
   fputs( "include\t", stdout );
   bytes( szFileName, strlen( szFileName ) );
   putchar( '\n' );
}

/* O Harbour padrão instala este callback, o que também habilita o
 * reconhecimento de HB_INLINE. As fixtures não usam código inline. */
static void unexpected_inline( void * cargo, char * szFunc,
                               char * pBuffer, HB_SIZE nSize, int iLine )
{
   HB_SYMBOL_UNUSED( cargo );
   HB_SYMBOL_UNUSED( szFunc );
   HB_SYMBOL_UNUSED( pBuffer );
   HB_SYMBOL_UNUSED( nSize );
   HB_SYMBOL_UNUSED( iLine );
   fputs( "HB_INLINE fora do perfil da sonda\n", stderr );
   exit( EXIT_FAILURE );
}

int main( int argc, char ** argv )
{
   PHB_PP_STATE pp;
   PHB_PP_TOKEN item;
   size_t sequence = 0;
   int errors;

   if( argc == 3 && strcmp( argv[ 1 ], "--lex" ) == 0 )
   {
      pp = hb_pp_lexNew( argv[ 2 ], strlen( argv[ 2 ] ) );
      if( ! pp )
         return 1;
      while( ( item = hb_pp_lexGet( pp ) ) != NULL )
         token( ++sequence, pp, item );
      hb_pp_free( pp );
      return 0;
   }

   if( argc < 6 )
   {
      fputs( "uso: probe include rules-or-- input output.ppo output.ppt [define...]\n"
             "     probe --lex buffer\n", stderr );
      return 2;
   }

   pp = hb_pp_new();
   hb_pp_init( pp, HB_TRUE, HB_FALSE, 0, NULL, NULL, NULL, NULL,
               NULL, NULL, unexpected_inline, NULL );
   hb_pp_setIncFunc( pp, included );
   hb_pp_addSearchPath( pp, argv[ 1 ], HB_FALSE );
   if( strcmp( argv[ 2 ], "-" ) == 0 )
      hb_pp_setStdRules( pp );
   else
      hb_pp_readRules( pp, argv[ 2 ] );
   hb_pp_initDynDefines( pp, HB_TRUE );
   for( int i = 6; i < argc; ++i )
      hb_pp_addDefine( pp, argv[ i ], NULL );
   hb_pp_setStdBase( pp );

   if( ! hb_pp_inFile( pp, argv[ 3 ], HB_FALSE, NULL, HB_TRUE ) ||
       ! hb_pp_outFile( pp, argv[ 4 ], NULL ) ||
       ! hb_pp_traceFile( pp, argv[ 5 ], NULL ) )
   {
      hb_pp_free( pp );
      return 1;
   }

   while( ( item = hb_pp_tokenGet( pp ) ) != NULL )
      token( ++sequence, pp, item );

   errors = hb_pp_errorCount( pp );
   hb_pp_free( pp );
   return errors || ferror( stdout );
}
