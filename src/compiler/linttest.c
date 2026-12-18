/* Experimental assignment observer. Only the test driver uses this cargo. */
#ifdef HB_LINT_TEST
#include "hbcomp.h"
#include "hblinttest.h"

HB_SIZE hb_lintOrigin( void * cargo, const char * file, int line, HB_SIZE column, HB_SIZE length )
{
   RUN * run = ( RUN * ) ( ( PHB_COMP ) cargo )->cargo;
   SITE * site;
   if( run->origins >= HB_U32_MAX )
      return 0;
   if( run->origins % 128 == 0 )
      run->sites = ( SITE * ) hb_xrealloc( run->sites, ( run->origins + 128 ) * sizeof( SITE ) );
   site = &run->sites[ run->origins++ ];
   site->file = hb_strdup( file );
   site->line = line;
   site->column = column;
   site->spelling = length == 1 ? '=' : ':';
   return run->origins;
}

void hb_lintAssignment( void * cargo, HB_SIZE id )
{
   RUN * run = ( RUN * ) cargo;
   char spelling, verdict = 0;
   if( ! id || id > run->origins )
   {
      ++run->unknown;
      return;
   }
   spelling = run->sites[ id - 1 ].spelling;
   switch( run->mode )
   {
      case DIRECT: verdict = spelling == '='; break;
      case MODULE:
      case BLOCK:  verdict = run->rule( run->block, spelling ); break;
      case WORKER: verdict = spelling; break;
   }
   if( run->count % 128 == 0 )
   {
      run->ids = ( HB_SIZE * ) hb_xrealloc( run->ids, ( run->count + 128 ) * sizeof( HB_SIZE ) );
      run->values = ( char * ) hb_xrealloc( run->values, run->count + 128 );
   }
   run->ids[ run->count ] = id;
   run->values[ run->count++ ] = verdict;
}

#endif
