/* Experimental Linux CLI. Select physical operator origins explicitly.
 * Uses private cargo only in this standalone compiler build. */
#ifdef HB_COMPARE_TEST
#include "hbcomp.h"

typedef struct
{
   const char * file;
   int line;
   HB_SIZE col;
   char * spelling;
} HB_CMP_SITE;

typedef struct
{
   char ** files;
   int count;
   HB_CMP_SITE * sites;
   HB_SIZE used;
   char * last;
   const char * selected;
} HB_CMP_RUN;

HB_SIZE hb_cmpOrigin( void * cargo, const char * file, int line, HB_SIZE col,
                       const char * token, HB_SIZE len )
{
   PHB_COMP comp = ( PHB_COMP ) cargo;
   HB_CMP_RUN * run = ( HB_CMP_RUN * ) comp->cargo;
   HB_CMP_SITE * site;
   if( ! run || ( ! comp->iLooseLevel && ! comp->iExactLevel && ! comp->iAssignmentLevel ) )
      return 0;
   if( ! run->last || strcmp( file, run->last ) != 0 )
   {
      char * path = realpath( file, NULL );
      int i;
      if( run->last )
         hb_xfree( run->last );
      run->last = hb_strdup( file );
      run->selected = NULL;
      if( path )
      {
         for( i = 0; i < run->count; ++i )
            if( strcmp( path, run->files[ i ] ) == 0 )
            {
               run->selected = run->files[ i ];
               break;
            }
         free( path );
      }
   }
   if( ! run->selected )
      return 0;
   if( run->used % 128 == 0 )
      run->sites = ( HB_CMP_SITE * ) hb_xrealloc( run->sites,
                               ( run->used + 128 ) * sizeof( HB_CMP_SITE ) );
   site = &run->sites[ run->used++ ];
   site->file = run->selected;
   site->line = line;
   site->col = col;
   site->spelling = hb_strndup( token, len );
   return run->used;
}

static void hb_cmpReport( HB_COMP_DECL, HB_SIZE origin, int level, int warning, int error )
{
   HB_CMP_RUN * run = ( HB_CMP_RUN * ) HB_COMP_PARAM->cargo;
   if( level && origin && run && origin <= run->used )
   {
      HB_CMP_SITE * site = &run->sites[ origin - 1 ];
      const char * module = HB_COMP_PARAM->currModule;
      int line = HB_COMP_PARAM->currLine;
      char col[ 32 ];
      hb_snprintf( col, sizeof( col ), "%lu", ( unsigned long ) site->col + 1 );
      HB_COMP_PARAM->currModule = site->file;
      HB_COMP_PARAM->currLine = site->line;
      if( level == 1 )
         hb_compGenWarning( HB_COMP_PARAM, hb_comp_szWarnings, 'W', warning, site->spelling, col );
      else
         hb_compGenError( HB_COMP_PARAM, hb_comp_szErrors, 'E', error, site->spelling, col );
      HB_COMP_PARAM->currModule = module;
      HB_COMP_PARAM->currLine = line;
   }
}

/* Only the grammar can distinguish an assignment from comparison. */
void hb_cmpAssignment( HB_COMP_DECL, HB_SIZE origin )
{
   HB_CMP_RUN * run = ( HB_CMP_RUN * ) HB_COMP_PARAM->cargo;
   if( origin && run && origin <= run->used &&
       strcmp( run->sites[ origin - 1 ].spelling, "=" ) == 0 )
      hb_cmpReport( HB_COMP_PARAM, origin, HB_COMP_PARAM->iAssignmentLevel,
                    HB_COMP_WARN_IMPLICIT_ASSIGNMENT, HB_COMP_ERR_IMPLICIT_ASSIGNMENT );
}

PHB_EXPR hb_cmpObserve( HB_COMP_DECL, PHB_EXPR expr, HB_SIZE origin )
{
   if( expr->ExprType == HB_EO_EQUAL || expr->ExprType == HB_EO_NE )
      hb_cmpReport( HB_COMP_PARAM, origin, HB_COMP_PARAM->iLooseLevel,
                    HB_COMP_WARN_COMPARISON, HB_COMP_ERR_COMPARISON );
   else if( expr->ExprType == HB_EO_EQ )
      hb_cmpReport( HB_COMP_PARAM, origin, HB_COMP_PARAM->iExactLevel,
                    HB_COMP_WARN_EXACT_COMPARISON, HB_COMP_ERR_EXACT_COMPARISON );
   return expr;
}

int hb_cmpMain( int argc, char ** argv )
{
   HB_CMP_RUN run = { 0 };
   int result = 1;
   HB_SIZE i;
   run.files = ( char ** ) hb_xgrab( sizeof( char * ) * argc );
   while( run.count + 1 < argc && strncmp( argv[ run.count + 1 ], "--own=", 6 ) == 0 )
   {
      const char * file = argv[ run.count + 1 ] + 6;
      char * path = realpath( file, NULL );
      if( ! path )
      {
         fprintf( stderr, "Unknown source: %s\n", file );
         goto cleanup;
      }
      run.files[ run.count++ ] = path;
   }
   if( ! run.count )
   {
      fputs( "Usage: compare --own=file [--own=file ...] module.prg [-ka0..2] [-kl0..2] [-kq0..2] [-ke0..2]\n", stderr );
      goto cleanup;
   }
   argv[ run.count ] = argv[ 0 ];
   result = hb_compMainExt( argc - run.count, ( const char * const * ) argv + run.count,
                            NULL, NULL, NULL, 0, &run, NULL, NULL );
cleanup:
   for( i = 0; i < run.used; ++i )
      hb_xfree( run.sites[ i ].spelling );
   if( run.sites )
      hb_xfree( run.sites );
   if( run.last )
      hb_xfree( run.last );
   while( run.count )
      free( run.files[ --run.count ] );
   hb_xfree( run.files );
   return result;
}
#endif
