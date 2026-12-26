/* Private to the experimental single-invocation compiler executable. */
#include "observer.h"

#include <errno.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdint.h>
#include <sys/stat.h>
#include <unistd.h>

typedef struct UP17_LINK
{
   const void * key;
   unsigned long id, parent;
   long offset;
   const char * name;
   char * bytes;
   struct stat stamp;
   struct UP17_LINK * next;
} UP17_LINK;

static FILE * stream;
static HB_BOOL failed;
static unsigned long count, next_id;
static uint32_t checksum = UINT32_C( 2166136261 );
static UP17_LINK * files, * sites, * owners, * params, * expressions;

static UP17_LINK * find( UP17_LINK * list, const void * key )
{
   while( list && list->key != key )
      list = list->next;
   return list;
}

static UP17_LINK * add( UP17_LINK ** list, const void * key )
{
   UP17_LINK * entry = ( UP17_LINK * ) calloc( 1, sizeof( *entry ) );

   if( ! entry || find( *list, key ) )
   {
      free( entry );
      failed = HB_TRUE;
      return NULL;
   }
   entry->key = key;
   entry->id = ++next_id;
   entry->next = *list;
   *list = entry;
   return entry;
}

static unsigned long remove_link( UP17_LINK ** list, const void * key )
{
   while( *list )
   {
      UP17_LINK * entry = *list;
      if( entry->key == key )
      {
         unsigned long id = entry->id;
         *list = entry->next;
         free( entry->bytes );
         free( entry );
         return id;
      }
      list = &entry->next;
   }
   return 0;
}

HB_BOOL up17_enabled( void )
{
   return stream && ! failed;
}

static void hex( char * result, const char * data, size_t len )
{
   static const char digits[] = "0123456789abcdef";
   size_t i;

   for( i = 0; i < len; ++i )
   {
      unsigned char byte = ( unsigned char ) data[ i ];
      result[ 2 * i ] = digits[ byte >> 4 ];
      result[ 2 * i + 1 ] = digits[ byte & 15 ];
   }
   result[ 2 * len ] = '\0';
}

const char * up17_hex( const char * text )
{
   static char buffers[ 2 ][ 2 * HB_PATH_MAX + 1 ];
   static unsigned int next;
   char * result = buffers[ next++ % 2 ];
   size_t len = text ? strlen( text ) : 0;
   if( len > HB_PATH_MAX )
   {
      failed = HB_TRUE;
      len = 0;
   }
   hex( result, text, len );
   return result;
}

void up17_event( const char * format, ... )
{
   if( up17_enabled() )
   {
      char record[ 8192 ];
      va_list args;
      int len, i;

      va_start( args, format );
      len = vsnprintf( record, sizeof( record ), format, args );
      va_end( args );
      if( len < 0 || ( size_t ) len >= sizeof( record ) - 1 )
      {
         failed = HB_TRUE;
         return;
      }
      record[ len++ ] = '\n';
      if( fwrite( record, 1, len, stream ) != ( size_t ) len )
         failed = HB_TRUE;
      for( i = 0; i < len; ++i )
         checksum = ( checksum ^ ( unsigned char ) record[ i ] ) * UINT32_C( 16777619 );
      ++count;
   }
}

void up17_start( void )
{
   const char * path = getenv( "UP17_EVENTS" );
   const char * run = getenv( "UP17_RUN" );

   if( path && run && strlen( run ) == 32 && strspn( run, "0123456789abcdef" ) == 32 )
   {
      stream = fopen( path, "wb" );
      up17_event( "begin\t1\t%s\tcompiler-prg", run );
   }
}

void up17_finish( int status )
{
   /* If any write fails, the consumer requires a complete verified footer. */
   if( stream )
   {
      if( ! failed && ! files && ! sites && ! owners && ! params && ! expressions )
      {
         fprintf( stream, "end\t%lu\t%08" PRIx32 "\t%d\n", count, checksum, status );
         fflush( stream );
      }
      fclose( stream );
      stream = NULL;
   }
}

FILE * up17_open( const char * path, const char * mode )
{
   FILE * file = hb_fopen( path, mode );
   int saved = errno;

   if( ! file && up17_enabled() )
      up17_event( "miss\t%s\t%d", up17_hex( path ), saved );
   errno = saved;
   return file;
}

static HB_BOOL stamp( FILE * file, struct stat * result )
{
   return fstat( fileno( file ), result ) == 0 && S_ISREG( result->st_mode );
}

void up17_file( FILE * file, const char * path )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = file ? add( &files, file ) : NULL;
      off_t offset = 0;
      struct stat * st;

      if( ! entry || ! stamp( file, &entry->stamp ) || entry->stamp.st_size > 16 * 1024 * 1024 )
      {
         failed = HB_TRUE;
         return;
      }
      st = &entry->stamp;
      up17_event( "file\t%lu\t%s\t%ju\t%ju\t%jd\t%jd\t%ld\t%jd\t%ld",
                  entry->id, up17_hex( path ), ( uintmax_t ) st->st_dev,
                  ( uintmax_t ) st->st_ino, ( intmax_t ) st->st_size,
                  ( intmax_t ) st->st_mtim.tv_sec, st->st_mtim.tv_nsec,
                  ( intmax_t ) st->st_ctim.tv_sec, st->st_ctim.tv_nsec );
      while( up17_enabled() && offset < st->st_size )
      {
         char bytes[ 1024 ], encoded[ 2049 ];
         off_t length = st->st_size - offset;
         ssize_t got = pread( fileno( file ), bytes,
                              length < ( off_t ) sizeof( bytes ) ? ( size_t ) length : sizeof( bytes ),
                              offset );
         if( got <= 0 )
         {
            failed = HB_TRUE;
            break;
         }
         hex( encoded, bytes, got );
         up17_event( "bytes\t%lu\t%jd\t%s", entry->id, ( intmax_t ) offset, encoded );
         offset += got;
      }
   }
}

void up17_close( FILE * file )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = find( files, file );
      struct stat current;
      if( ! entry || ! stamp( file, &current ) ||
          current.st_dev != entry->stamp.st_dev || current.st_ino != entry->stamp.st_ino ||
          current.st_size != entry->stamp.st_size ||
          current.st_mtim.tv_sec != entry->stamp.st_mtim.tv_sec ||
          current.st_mtim.tv_nsec != entry->stamp.st_mtim.tv_nsec ||
          current.st_ctim.tv_sec != entry->stamp.st_ctim.tv_sec ||
          current.st_ctim.tv_nsec != entry->stamp.st_ctim.tv_nsec )
         failed = HB_TRUE;
      else
         up17_event( "close\t%lu", remove_link( &files, file ) );
   }
}

void up17_site( PHB_PP_TOKEN token, FILE * file, long offset, const char * bytes, HB_SIZE len )
{
   if( up17_enabled() )
   {
      UP17_LINK * source = find( files, file );
      UP17_LINK * entry = source ? add( &sites, token ) : NULL;

      if( entry )
      {
         entry->parent = source->id;
         entry->offset = offset;
         entry->bytes = ( char * ) malloc( 2 * len + 1 );
         if( entry->bytes )
            hex( entry->bytes, bytes, len );
         else
            failed = HB_TRUE;
      }
   }
}

void up17_token_end( PHB_PP_TOKEN token )
{
   if( sites )
      remove_link( &sites, token );
}

unsigned long up17_token( PHB_PP_TOKEN token, const char * name )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = find( sites, token );
      unsigned long id = ++next_id;

      if( entry )
         up17_event( "token\t%lu\t%lu\t%ld\t%s\t%s", id, entry->parent,
                     entry->offset, entry->bytes, up17_hex( name ) );
      else
         up17_event( "token\t%lu\t0\t-1\t\t%s", id, up17_hex( name ) );
      return id;
   }
   return 0;
}

static HB_BOOL named_function( PHB_HFUNC func )
{
   return func && func->szName && ! func->pOwner &&
          !( func->funFlags & ( HB_FUNF_FILE_DECL | HB_FUNF_FILE_FIRST | HB_FUNF_EXTBLOCK ) );
}

void up17_insert( PHB_HFUNC owner, PHB_HVAR var, unsigned long site, int slot )
{
   if( site && up17_enabled() && named_function( owner ) )
   {
      UP17_LINK * function = find( owners, owner );
      UP17_LINK * entry;

      if( ! function )
      {
         function = add( &owners, owner );
         if( function )
            up17_event( "owner\t%lu\t%s", function->id, up17_hex( owner->szName ) );
      }
      entry = function ? add( &params, var ) : NULL;
      if( entry )
      {
         entry->parent = function->id;
         up17_event( "param\t%lu\t%lu\t%lu\t%d", entry->id, entry->parent, site, slot );
      }
   }
}

void up17_owner_end( PHB_HFUNC owner )
{
   if( owners )
      remove_link( &owners, owner );
}

void up17_var_end( PHB_HVAR var )
{
   if( params )
      remove_link( &params, var );
}

PHB_EXPR up17_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   PHB_HFUNC owner = HB_COMP_PARAM->functions.pLast;
   UP17_LINK * function;

   if( site && up17_enabled() && ( function = find( owners, owner ) ) != NULL )
   {
      UP17_LINK * entry = add( &expressions, expr );
      if( entry )
      {
         entry->parent = function->id;
         entry->name = expr->value.asSymbol.name;
         up17_event( "expr\t%lu\t%lu\t%lu", entry->id, entry->parent, site );
      }
   }
   return expr;
}

void up17_expr_end( PHB_EXPR expr )
{
   unsigned long id = expressions ? remove_link( &expressions, expr ) : 0;
   if( id )
      up17_event( "retire\t%lu", id );
}

void up17_resolved( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var, int slot, int scope, char access )
{
   UP17_LINK * occurrence, * parameter, * function;
   if( expr && up17_enabled() && scope == HB_VS_LOCAL_VAR &&
       ( occurrence = find( expressions, expr ) ) != NULL &&
       ( parameter = find( params, var ) ) != NULL &&
       ( function = find( owners, HB_COMP_PARAM->functions.pLast ) ) != NULL &&
       occurrence->parent == function->id && parameter->parent == function->id &&
       expr->value.asSymbol.name == occurrence->name )
      up17_event( "bind\t%lu\t%lu\t%d\t%c", occurrence->id, parameter->id, slot, access );
}

void up17_module( const char * path )
{
   if( up17_enabled() )
      up17_event( "module\t%s", up17_hex( path ) );
}
