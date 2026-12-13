/* Standalone probe. Compile with ppcore.c using the same token layout. */
#define _HB_PP_INTERNAL
#include "hbpp.h"
#include "hbverbld.h"

HB_MAXINT hb_verRevision( void )
{
   return HB_VER_REVID;
}

static HB_SIZE origin( void * cargo, const char * file, int line, HB_SIZE col, HB_SIZE len )
{
   HB_SIZE id = ++( *( HB_SIZE * ) cargo );
   printf( "src\t%lu\t%s\t%d\t%lu\t%lu\n", ( unsigned long ) id,
           file ? file : "", line, ( unsigned long ) col, ( unsigned long ) len );
   return id;
}

static void ruleMatch( void * cargo, const char * kind, HB_SIZE rule, HB_SIZE use )
{
   HB_SYMBOL_UNUSED( cargo );
   printf( "rule\t%lu\t%s\t%lu\n", ( unsigned long ) rule, kind, ( unsigned long ) use );
}

static void marker( void * cargo, const HB_PP_TOKEN * rule, HB_USHORT match,
                    const HB_PP_RESULT * input, const HB_PP_TOKEN * output )
{
   const HB_PP_TOKEN * token;
   HB_SYMBOL_UNUSED( cargo );
   HB_SYMBOL_UNUSED( match );
   HB_SYMBOL_UNUSED( output );
   if( HB_PP_TOKEN_TYPE( rule->type ) != HB_PP_RMARKER_REGULAR )
      for( token = input->pFirstToken; token != input->pNextExpr; token = token->pNext )
         if( token->origin )
            printf( "transformed\t%lu\n", ( unsigned long ) token->origin );
}

/* Match the test compiler's -w0 for hbclass.ch. Reject other requests. */
static HB_BOOL compilerSwitch( void * cargo, const char * name, int * value, HB_BOOL set )
{
   HB_SYMBOL_UNUSED( cargo );
   if( ! set && strcmp( name, "w" ) == 0 )
   {
      *value = 0;
      return HB_FALSE;
   }
   return HB_TRUE;
}

int main( int argc, char ** argv )
{
   PHB_PP_STATE pp;
   PHB_PP_TOKEN token;
   HB_SIZE count = 0;
   int i, status = 1;
   if( argc < 2 )
      return 2;
   pp = hb_pp_new();
   hb_pp_init( pp, HB_TRUE, HB_FALSE, 0, &count, NULL, NULL, NULL, NULL, NULL, NULL, compilerSwitch );
   pp->pOriginFunc = origin;
   pp->pRuleFunc = ruleMatch;
   pp->pMarkerFunc = marker;
   for( i = 2; i < argc; ++i )
      hb_pp_addDefine( pp, argv[ i ], NULL );
   if( hb_pp_inFile( pp, argv[ 1 ], HB_TRUE, NULL, HB_TRUE ) )
   {
      while( ( token = hb_pp_tokenGet( pp ) ) != NULL )
         if( HB_PP_TOKEN_TYPE( token->type ) == HB_PP_TOKEN_KEYWORD )
            printf( "id\t%lu\t%.*s\n", ( unsigned long ) token->origin,
                    ( int ) token->len, token->value );
      status = hb_pp_errorCount( pp ) != 0;
   }
   hb_pp_free( pp );
   return status;
}
