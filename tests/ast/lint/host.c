/* Linux microbenchmark. One compiler invocation per PRG, one VM per batch.
 * The child sees only a batch of operator spellings. Locations stay local. */
#include "hbcomp.h"
#include "hbapiitm.h"
#include "hbvm.h"
#include <time.h>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <spawn.h>
#include <errno.h>

extern char ** environ;
extern int lintPreferExplicit( void *, char );
#include "hblinttest.h"

static int evalRule( void * block, char spelling )
{
   PHB_ITEM arg = hb_itemPutC( NULL, spelling == '=' ? "=" : ":=" );
   int result = hb_itemGetL( hb_vmEvalBlockV( ( PHB_ITEM ) block, 1, arg ) );
   hb_itemRelease( arg );
   return result;
}

static int transfer( int fd, void * buffer, size_t n, int writing )
{
   char * p = ( char * ) buffer;
   while( n )
   {
      ssize_t done = writing ? send( fd, p, n, MSG_NOSIGNAL ) : read( fd, p, n );
      if( done < 0 && errno == EINTR ) continue;
      if( done <= 0 ) return 0;
      p += done;
      n -= done;
   }
   return 1;
}

HB_FUNC( LINTWORKER )
{
   HB_SIZE n, i;
   PHB_ITEM block = hb_param( 1, HB_IT_BLOCK );
   while( transfer( 9, &n, sizeof( n ), 0 ) && n && n <= 10000000 )
   {
      char * data = ( char * ) hb_xgrab( n );
      if( ! transfer( 9, data, n, 0 ) ) { hb_xfree( data ); break; }
      for( i = 0; i < n; ++i )
         data[ i ] = evalRule( block, data[ i ] );
      if( ! transfer( 9, data, n, 1 ) ) { hb_xfree( data ); break; }
      hb_xfree( data );
   }
}

static int workerFd = -1;
static pid_t workerPid;
static void stopWorker( void )
{
   close( workerFd );
   while( waitpid( workerPid, NULL, 0 ) < 0 && errno == EINTR ) {}
}

static int startWorker( void )
{
   int sock[ 2 ], rc;
   posix_spawn_file_actions_t io;
   char * args[] = { "lintbench", "worker", NULL };
   if( socketpair( AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, sock ) ) return 0;
   posix_spawn_file_actions_init( &io );
   posix_spawn_file_actions_adddup2( &io, sock[ 1 ], 9 );
   rc = posix_spawn( &workerPid, "/proc/self/exe", &io, NULL, args, environ );
   posix_spawn_file_actions_destroy( &io );
   close( sock[ 1 ] );
   if( rc ) { close( sock[ 0 ] ); return 0; }
   workerFd = sock[ 0 ];
   atexit( stopWorker );
   return 1;
}

static double micros( void )
{
   struct timespec t;
   clock_gettime( CLOCK_MONOTONIC, &t );
   return t.tv_sec * 1000000.0 + t.tv_nsec / 1000.0;
}

HB_FUNC( LINTCOMPILE )
{
   RUN run = { 0 };
   PHB_ITEM args = hb_param( 2, HB_IT_ARRAY );
   HB_SIZE i, argc = hb_arrayLen( args );
   const char ** argv = ( const char ** ) hb_xgrab( ( argc + 2 ) * sizeof( char * ) );
   double start, elapsed;
   int status;
   argv[ 0 ] = "harbour";
   for( i = 1; i <= argc; ++i ) argv[ i ] = hb_arrayGetCPtr( args, i );
   argv[ argc + 1 ] = NULL;
   run.mode = hb_parni( 1 );
   run.block = hb_param( 3, HB_IT_BLOCK );
   run.rule = run.mode == BLOCK ? evalRule : lintPreferExplicit;
   start = micros();
   status = hb_compMainExt( ( int ) argc + 1, argv, NULL, NULL, NULL, 0,
                            run.mode == OFF ? NULL : &run, NULL, NULL );
   if( ! status && run.mode == WORKER && run.count )
   {
      if( ( workerFd < 0 && ! startWorker() ) ||
          ! transfer( workerFd, &run.count, sizeof( run.count ), 1 ) ||
          ! transfer( workerFd, run.values, run.count, 1 ) ||
          ! transfer( workerFd, run.values, run.count, 0 ) )
         status = 1;
   }
   elapsed = micros() - start;
   if( ! status )
   {
      PHB_ITEM result = hb_itemArrayNew( 4 ), hits = hb_itemArrayNew( 0 );
      for( i = 0; i < run.count; ++i )
      {
         if( run.values[ i ] )
         {
            SITE * s = &run.sites[ run.ids[ i ] - 1 ];
            PHB_ITEM hit = hb_itemArrayNew( 3 );
            hb_arraySetC( hit, 1, s->file );
            hb_arraySetNI( hit, 2, s->line );
            hb_arraySetNS( hit, 3, s->column );
            hb_arrayAddForward( hits, hit );
            hb_itemRelease( hit );
         }
      }
      hb_arraySetND( result, 1, elapsed );
      hb_arraySetNS( result, 2, run.count );
      hb_arraySetNS( result, 3, run.unknown );
      hb_arraySet( result, 4, hits );
      hb_itemRelease( hits );
      hb_itemReturnRelease( result );
   }
   for( i = 0; i < run.origins; ++i ) hb_xfree( run.sites[ i ].file );
   if( run.sites ) hb_xfree( run.sites );
   if( run.ids ) hb_xfree( run.ids );
   if( run.values ) hb_xfree( run.values );
   hb_xfree( argv );
}
