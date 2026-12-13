/* Regression test for the internal preprocessor marker observer. */
#define _HB_PP_INTERNAL
#include "hbpp.h"
#include "hbverbld.h"

HB_MAXINT hb_verRevision( void )
{
   return HB_VER_REVID;
}

typedef struct
{
   int count;
   int errors;
   HB_BOOL asText;
   HB_USHORT index;
} CHECK;

static void observe( void * cargo, const HB_PP_TOKEN * marker,
                     HB_USHORT match, const HB_PP_RESULT * input,
                     const HB_PP_TOKEN * output )
{
   CHECK * check = ( CHECK * ) cargo;
   const HB_PP_TOKEN * source = input->pFirstToken;
   HB_BOOL quoted = check->asText && check->count == 1;

   if( check->count == 0 )
      check->index = marker->index;
   if( match != 0 || ! marker->index || marker->index != check->index ||
       ! source || source == input->pNextExpr || source->pNext != input->pNextExpr ||
       source->len != 5 || memcmp( source->value, "cNome", 5 ) != 0 ||
       HB_PP_TOKEN_TYPE( source->type ) != HB_PP_TOKEN_KEYWORD ||
       HB_PP_TOKEN_TYPE( marker->type ) !=
          ( quoted ? HB_PP_RMARKER_STRSTD : HB_PP_RMARKER_REGULAR ) ||
       ! output || output == source || output->pNext || output->len != 5 ||
       memcmp( output->value, "cNome", 5 ) != 0 ||
       HB_PP_TOKEN_TYPE( output->type ) !=
          ( quoted ? HB_PP_TOKEN_STRING : HB_PP_TOKEN_KEYWORD ) )
      ++check->errors;
   ++check->count;
}

static int run( HB_BOOL asText, HB_BOOL enabled )
{
   PHB_PP_STATE pp = hb_pp_new();
   CHECK check = { 0, 0, HB_FALSE, 0 };
   HB_SIZE len;
   int calls = 0;
   const char * line;

   check.asText = asText;
   hb_pp_init( pp, HB_TRUE, HB_FALSE, 0, &check, NULL, NULL, NULL, NULL, NULL, NULL, NULL );
   if( enabled )
      pp->pMarkerFunc = observe;
   if( asText )
      hb_pp_addDefine( pp, "AS_TEXT", NULL );
   if( ! hb_pp_inFile( pp, "duplo.prg", HB_TRUE, NULL, HB_TRUE ) )
      ++check.errors;
   else
   {
      while( ( line = hb_pp_nextLine( pp, &len ) ) != NULL && len )
         if( strstr( line, asText ? "QOut( cNome, \"cNome\" )" : "QOut( cNome, cNome )" ) )
            ++calls;
   }
   check.errors += hb_pp_errorCount( pp );
   hb_pp_free( pp );
   if( calls != 1 || check.count != ( enabled ? 2 : 0 ) || check.errors )
   {
      fprintf( stderr, "text=%d enabled=%d calls=%d events=%d errors=%d\n",
               asText, enabled, calls, check.count, check.errors );
      return 1;
   }
   return 0;
}

int main( void )
{
   int errors = run( HB_FALSE, HB_FALSE );
   errors += run( HB_TRUE, HB_FALSE );
   errors += run( HB_FALSE, HB_TRUE );
   errors += run( HB_TRUE, HB_TRUE );
   return errors ? 1 : 0;
}
