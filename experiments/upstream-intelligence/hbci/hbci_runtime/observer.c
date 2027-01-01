/* Private to the experimental single-invocation compiler executable. */
#include "observer.h"
#include "hbpcode.h"

#include <errno.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdint.h>
#include <sys/stat.h>
#include <unistd.h>

typedef struct UP17_LINK
{
   const void * key;
   PHB_EXPR arguments;
   unsigned long id, parent, site, block;
   long offset;
   char role;
   const char * name;
   char * bytes;
   struct stat stamp;
   struct UP17_LINK * next;
} UP17_LINK;

typedef struct UP18_PCODE
{
   PHB_HFUNC function;
   unsigned long expression, symbol, owner;
   HB_SIZE initial, current, block_base;
   HB_BOOL embedded, block_location_lost;
   HB_USHORT slot;
   HB_BOOL removed;
   struct UP18_PCODE * next;
} UP18_PCODE;

static UP18_PCODE * call_positions;

static FILE * stream;
static HB_BOOL failed;
static unsigned long count, next_id;
static uint32_t checksum = UINT32_C( 2166136261 );
static UP17_LINK * files, * owners, * declarations, * expressions;
/* PP tokens dominate the live descriptor population. Hash by identity while
 * keeping the existing event IDs and allocation/retirement semantics. */
#define UP17_SITE_BUCKETS 8192
static UP17_LINK * site_buckets[ UP17_SITE_BUCKETS ];
static size_t site_count;
static UP17_LINK * parameters, * captures, * symbols, * rules;
static unsigned long syntax_block;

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

static UP17_LINK ** site_bucket( const void * token )
{
   uintptr_t key = ( uintptr_t ) token;
   key ^= key >> 16;
   key *= ( uintptr_t ) UINT32_C( 0x9e3779b1 );
   key ^= key >> 16;
   return &site_buckets[ key & ( UP17_SITE_BUCKETS - 1 ) ];
}

static UP17_LINK * add_site( const void * token )
{
   UP17_LINK * entry = add( site_bucket( token ), token );
   if( entry )
      ++site_count;
   return entry;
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

/* Preview only. Count at decision sites, independently of record writes. */
static int preview, discarding;
static unsigned long transitions, relations;
static const char * session;
static unsigned long firings, outputs, callees, steps;

int hbci_preview( void )
{
   return preview && up17_enabled();
}

void hbci_output( unsigned long event, unsigned long input, unsigned long literal, const char * value )
{
   if( hbci_preview() )
   {
      ++outputs;
      up17_event( "pp-output\t%lu\t%lu\t%lu\t%s", event, input, literal, up17_hex( value ) );
   }
}

static unsigned long lexed, names, bindings, discarded, eliminated;

void hbci_token( int code, unsigned long site, int identifier, int macro )
{
   if( preview )
   {
      ++lexed;
      up17_event( "lexeme\t%d\t%lu\t%d\t%d", code, site, identifier, macro );
   }
}

void hbci_name( unsigned long site )
{
   if( preview )
   {
      ++names;
      up17_event( "obligation\t%lu", site );
   }
}

void hbci_discard( int active )
{
   discarding = active;
   if( preview )
   {
      if( active )
      {
         ++discarded;
         up17_event( "discard-iif" );
      }
   }
}

void up17_start( void )
{
   const char * path = getenv( "UP18B_EVENTS" );
   const char * run = getenv( "UP18B_RUN" );

   if( path && run && strlen( run ) == 32 && strspn( run, "0123456789abcdef" ) == 32 )
   {
      stream = fopen( path, "wb" );
      preview = getenv( "HBCI_PREVIEW" ) != NULL;
      session = run;
      up17_event( "begin\t16\t%s\tcompiler-prg", run );
   }
}

void up17_finish( int status )
{
   /* If any write fails, the consumer requires a complete verified footer. */
   if( stream )
   {
      if( ! failed && ! files && ! site_count && ! owners && ! declarations && ! expressions &&
          ! parameters && ! captures && ! symbols && ! rules && ! syntax_block )
      {
         up17_event( "relations\t%lu", relations );
         up17_event( "transitions\t%lu", transitions );
         if( preview )
            up17_event( "coverage\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu",
                        lexed, names, bindings, discarded, eliminated, firings, outputs, callees, steps );
         fprintf( stream, "end\t%lu\t%08" PRIx32 "\t%d\n", count, checksum, status );
         fflush( stream );
      }
      fclose( stream );
      stream = NULL;
   }
}

FILE * up17_open( const char * path, const char * mode, FILE * parent, int line )
{
   FILE * file = hb_fopen( path, mode );
   int saved = errno;

   if( ! file && up17_enabled() )
   {
      UP17_LINK * context = parent ? find( files, parent ) : NULL;
      up17_event( "miss\t%s\t%d\t%lu\t%d", up17_hex( path ), saved,
                  context ? context->id : 0, line );
   }
   errno = saved;
   return file;
}

static HB_BOOL stamp( FILE * file, struct stat * result )
{
   return fstat( fileno( file ), result ) == 0 && S_ISREG( result->st_mode );
}

void up17_file( FILE * file, const char * path, FILE * parent, int line )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = file ? add( &files, file ) : NULL;
      off_t offset = 0;
      struct stat * st;
      UP17_LINK * context = parent ? find( files, parent ) : NULL;

      if( ! entry || ! stamp( file, &entry->stamp ) || entry->stamp.st_size > 16 * 1024 * 1024 )
      {
         failed = HB_TRUE;
         return;
      }
      st = &entry->stamp;
      up17_event( "file\t%lu\t%s\t%ju\t%ju\t%jd\t%jd\t%ld\t%jd\t%ld\t%lu\t%d",
                  entry->id, up17_hex( path ), ( uintmax_t ) st->st_dev,
                  ( uintmax_t ) st->st_ino, ( intmax_t ) st->st_size,
                  ( intmax_t ) st->st_mtim.tv_sec, st->st_mtim.tv_nsec,
                  ( intmax_t ) st->st_ctim.tv_sec, st->st_ctim.tv_nsec,
                  context ? context->id : 0, line );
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
      UP17_LINK * entry = source ? add_site( token ) : NULL;

      if( entry )
      {
         entry->parent = source->id;
         entry->offset = offset;
         entry->bytes = ( char * ) malloc( 2 * len + 1 );
         if( entry->bytes )
         {
            hex( entry->bytes, bytes, len );
            up17_event( "pp-leaf\t%lu\t%lu\t%ld\t%s", entry->id, entry->parent,
                        entry->offset, entry->bytes );
         }
         else
            failed = HB_TRUE;
      }
   }
}

void up17_token_end( PHB_PP_TOKEN token )
{
   if( site_count && remove_link( site_bucket( token ), token ) )
      --site_count;
}

unsigned long up18_pp_origin( PHB_PP_TOKEN token )
{
   UP17_LINK * entry = up17_enabled() && token ? find( *site_bucket( token ), token ) : NULL;
   return entry ? entry->id : 0;
}

void up18_pp_step( PHB_PP_TOKEN token, const char * kind, unsigned long left, unsigned long right, unsigned long expansion )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry;
      up17_token_end( token );
      ++steps;
      entry = add_site( token );
      if( entry )
         up17_event( "pp-step\t%lu\t%s\t%lu\t%lu\t%lu", entry->id, kind, left, right, expansion );
   }
}

void up26_pp_clone( PHB_PP_TOKEN result, PHB_PP_TOKEN source )
{
   unsigned long origin = up18_pp_origin( source );
   if( origin )
      up18_pp_step( result, "argument", origin, 0, 0 );
}

unsigned long up26_rule( const void * rule, PHB_PP_TOKEN match, const char * kind, const char * action )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = find( rules, rule );
      if( ! entry )
      {
         entry = add( &rules, rule );
         if( entry )
            up17_event( "pp-rule\t%lu\t%s\t%s\t%s\t%lu", entry->id, kind, action,
                        up17_hex( match->value ), up18_pp_origin( match ) );
      }
      return entry ? entry->id : 0;
   }
   return 0;
}

void up26_rule_end( const void * rule, const char * action, PHB_PP_TOKEN site )
{
   if( up17_enabled() )
   {
      unsigned long id = remove_link( &rules, rule );
      if( id )
         up17_event( "pp-rule-end\t%lu\t%s\t%lu", id, action, up18_pp_origin( site ) );
   }
}

unsigned long up26_expand( const void * rule, PHB_PP_TOKEN match, const char * kind,
                           unsigned long trigger, int exact, int line )
{
   unsigned long id = up26_rule( rule, match, kind, "preexisting" );
   if( id )
   {
      unsigned long event = ++next_id;
      ++firings;
      up17_event( "pp-expand\t%lu\t%lu\t%lu\t%d\t%d", event, id, trigger, exact, line );
      return event;
   }
   return 0;
}

void up26_pp_preview( unsigned long expansion, const char * kind, unsigned int marker,
                      unsigned int partition, const char * value )
{
   if( expansion && up17_enabled() )
   {
      char encoded[ 513 ];
      size_t length = strlen( value );
      hex( encoded, value, length > 256 ? 256 : length );
      up17_event( "pp-preview\t%lu\t%s\t%u\t%u\t%zu\t%s",
                  expansion, kind, marker, partition, length, encoded );
   }
}

unsigned long up17_token( PHB_PP_TOKEN token, const char * name )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = find( *site_bucket( token ), token );
      unsigned long id = ++next_id;

      if( entry && entry->parent )
         up17_event( "token\t%lu\t%lu\t%ld\t%s\t%s\t%lu", id, entry->parent,
                     entry->offset, entry->bytes, up17_hex( name ), entry->id );
      else
         up17_event( "token\t%lu\t0\t-1\t\t%s\t%lu", id, up17_hex( name ),
                     entry ? entry->id : 0 );
      return id;
   }
   return 0;
}

/* The synthetic statics emitter borrows the native owner's context.
 * An untracked block stops the walk, so generated work is never attributed
 * to a routine through a speculative or macro block. */
static UP17_LINK * owner_for( PHB_HFUNC frame )
{
   if( frame && frame->pOwner &&
       ( frame->cScope & HB_FS_INITEXIT ) == HB_FS_INITEXIT )
      frame = frame->pOwner;
   return find( owners, frame );
}

void hbci_callee( HB_COMP_DECL, unsigned long site )
{
   if( hbci_preview() )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      ++callees;
      up17_event( "callee\t%lu\t%lu", site, frame ? frame->id : 0 );
   }
}

void up18_owner( PHB_HFUNC frame, unsigned long site, PHB_HFUNC parent, const char * kind )
{
   if( up17_enabled() )
   {
      UP17_LINK * outer = owner_for( parent );
      UP17_LINK * entry = add( &owners, frame );
      if( entry )
      {
         entry->parent = outer ? outer->id : 0;
         entry->site = site;
         entry->role = kind[ 0 ];
         up17_event( "owner\t%lu\t%lu\t%lu\t%s\t%s", entry->id, entry->parent, site,
                     kind, up17_hex( frame->szName ) );
      }
   }
}

void up18_function( HB_COMP_DECL, const char * name, HB_SYMBOLSCOPE scope, int type,
                    unsigned long site )
{
   hb_compFunctionAdd( HB_COMP_PARAM, name, scope, type );
   if( up17_enabled() )
   {
      UP17_LINK * owner = owner_for( HB_COMP_PARAM->functions.pLast );
      if( owner )
      {
         owner->role = 'F';
         up17_event( "routine\t%lu\t%lu\t%s\t%d\t%s\t%s", owner->id, site,
                     type & HB_FUNF_PROCEDURE ? "PROCEDURE" : "FUNCTION",
                     ( scope & HB_FS_STATIC ) != 0, up17_hex( name ),
                     scope & HB_FS_INIT ? "init" : scope & HB_FS_EXIT ? "exit" :
                     scope & HB_FS_STATIC ? "static" : "public" );
      }
   }
}

/* This context lives only across the synchronous native variable insertion. */
static const HB_VARTYPE * written_type;
static UP17_LOCATION written_syntax;

void up18_dimension( HB_COMP_DECL, const char * name, PHB_VARTYPE storage,
                     unsigned long site, PHB_VARTYPE declared, UP17_LOCATION syntax )
{
   written_type = declared;
   written_syntax = syntax;
   up18_variable( HB_COMP_PARAM, name, storage, site );
   written_type = NULL;
}

void up18_typed_variable( HB_COMP_DECL, const char * name, PHB_VARTYPE type,
                          unsigned long site, UP17_LOCATION syntax )
{
   up18_dimension( HB_COMP_PARAM, name, type, site, type, syntax );
}

void up18_insert( PHB_HFUNC owner, PHB_HVAR var, unsigned long site, int slot, int scope )
{
   if( site && up17_enabled() )
   {
      UP17_LINK * frame = find( owners, owner );
      UP17_LINK * entry = frame ? add( &declarations, var ) : NULL;
      if( entry )
      {
         const char * category;
         entry->parent = frame->id;
         if( scope == HB_VSCOMP_STATIC )
            category = frame->role == 'M' ? "MODULE_STATIC" : "FUNCTION_STATIC";
         else if( scope == HB_VSCOMP_PARAMETER )
            category = frame->role == 'B' ? "BLOCK_PARAMETER" : "PARAMETER";
         else
            category = "LOCAL";
         up17_event( "decl\t%lu\t%lu\t%lu\t%d\t%s", entry->id, entry->parent,
                     site, slot, category );
#if ! defined( HB_HBCI_SUPPRESS_DECLARED_TYPE )
         if( written_type && ( scope == HB_VSCOMP_LOCAL ||
                               ( scope == HB_VSCOMP_STATIC && frame->role == 'M' ) ||
                               ( scope == HB_VSCOMP_PARAMETER && frame->role == 'F' ) ) )
            up17_event( "declared-type\t%lu\t%d\t%u\t%s\t%lu\t%lu",
                        entry->id, written_syntax.type_token,
                        ( unsigned int ) written_type->cVarType,
                        up17_hex( written_type->szFromClass ),
                        written_syntax.type_token ? written_syntax.first : 0,
                        written_syntax.type_token ? written_syntax.last : 0 );
#endif
      }
   }
}

PHB_EXPR up18_block( PHB_EXPR expr, unsigned long site )
{
   if( up17_enabled() )
   {
      UP17_LINK * entry = add( &expressions, expr );
      if( entry )
      {
         entry->site = site;
         entry->role = 'B';
         entry->block = syntax_block;
         syntax_block = entry->id;
      }
   }
   return expr;
}

void up18_block_syntax_end( PHB_EXPR expr )
{
   UP17_LINK * entry = syntax_block ? find( expressions, expr ) : NULL;
   if( entry && entry->role == 'B' && entry->id == syntax_block )
      syntax_block = entry->block;
}

void up18_block_start( HB_COMP_DECL, PHB_EXPR block, int pass )
{
   PHB_HFUNC parent = HB_COMP_PARAM->functions.pLast;
   hb_compCodeBlockStart( HB_COMP_PARAM, pass );
   if( ! pass && up17_enabled() )
   {
      UP17_LINK * entry = find( expressions, block );
      UP17_LINK * outer = owner_for( parent );
      if( entry && entry->role == 'B' && outer )
      {
         if( entry->block == outer->block )
         {
            PHB_HFUNC frame = HB_COMP_PARAM->functions.pLast;
            UP17_LINK * owner;
            up18_owner( frame, entry->site, parent, "BLOCK" );
            owner = find( owners, frame );
            if( owner )
               owner->block = entry->id;
         }
         else
            up17_event( "block-gap\t%lu", entry->site );
      }
   }
}

PHB_EXPR up18_parameter( HB_COMP_DECL, PHB_EXPR block, const char * name, HB_BYTE type,
                         unsigned long site )
{
   PHB_CBVAR * link;
   UP17_LINK * entry;
   PHB_EXPR result;

   if( ! site || ! up17_enabled() )
      return hb_compExprCBVarAdd( block, name, type, HB_COMP_PARAM );
   link = &block->value.asCodeblock.pLocals;
   while( *link )
      link = &( *link )->pNext;
   result = hb_compExprCBVarAdd( block, name, type, HB_COMP_PARAM );
   if( *link && ( entry = add( &parameters, *link ) ) != NULL )
      entry->site = site;
   return result;
}

unsigned long up18_parameter_site( PHB_CBVAR var )
{
   UP17_LINK * entry = parameters ? find( parameters, var ) : NULL;
   return entry ? entry->site : 0;
}

void up18_parameters_end( PHB_CBVAR var )
{
   while( var && parameters )
   {
      remove_link( &parameters, var );
      var = var->pNext;
   }
}

void up18_capture( PHB_HFUNC owner, PHB_HVAR descriptor, PHB_HVAR original, int slot )
{
   if( up17_enabled() )
   {
      UP17_LINK * frame = find( owners, owner );
      UP17_LINK * origin = find( declarations, original );
      UP17_LINK * entry = frame && origin ? add( &captures, descriptor ) : NULL;
      if( entry )
      {
         entry->parent = frame->id;
         entry->site = origin->id;
         up17_event( "capture\t%lu\t%lu\t%lu\t%d", entry->id, frame->id, origin->id, slot );
      }
   }
}

void up18_capture_slot( PHB_HVAR descriptor, int slot )
{
   UP17_LINK * entry = captures ? find( captures, descriptor ) : NULL;
   if( entry )
      up17_event( "capture-slot\t%lu\t%d", entry->id, slot );
}

void up18_capture_end( PHB_HVAR descriptor )
{
   unsigned long id = captures ? remove_link( &captures, descriptor ) : 0;
   if( id )
      up17_event( "capture-end\t%lu", id );
}

/* Line provenance is valid only in the original frame, before compaction. */
typedef struct HB_FLOW_LINE
{
   PHB_HFUNC frame;
   HB_SIZE pc;
   unsigned long line;
   const char * module;
   struct HB_FLOW_LINE * next;
} HB_FLOW_LINE;

static HB_FLOW_LINE * flow_lines;

void hbci_line_emit( HB_COMP_DECL )
{
   if( up17_enabled() && getenv( "HBCI_FLOW" ) )
   {
      HB_FLOW_LINE * item = ( HB_FLOW_LINE * ) hb_xgrab( sizeof( HB_FLOW_LINE ) );
      item->frame = HB_COMP_PARAM->functions.pLast;
      item->pc = item->frame->nPCodePos;
      item->line = HB_COMP_PARAM->currLine;
      item->module = HB_COMP_PARAM->currModule;
      item->next = flow_lines;
      flow_lines = item;
   }
}

const char * hbci_line_origin( PHB_HFUNC frame, HB_SIZE pc, unsigned long line )
{
   HB_FLOW_LINE * item;
   for( item = flow_lines; item; item = item->next )
      if( item->frame == frame && item->pc == pc )
         return item->line == line && item->module ? up17_hex( item->module ) : "-";
   return "-";
}

static void flow_forget( PHB_HFUNC frame )
{
   HB_FLOW_LINE ** link = &flow_lines;
   while( *link )
   {
      HB_FLOW_LINE * item = *link;
      if( item->frame == frame )
      {
         *link = item->next;
         hb_xfree( item );
      }
      else
         link = &item->next;
   }
}

void up17_owner_end( PHB_HFUNC owner )
{
   unsigned long id = owners ? remove_link( &owners, owner ) : 0;
   UP18_PCODE ** link = &call_positions;
   flow_forget( owner );
   while( *link )
   {
      UP18_PCODE * p = *link;
      if( p->function == owner )
      {
         *link = p->next;
         free( p );
      }
      else
         link = &p->next;
   }
   if( id )
      up17_event( "owner-end\t%lu", id );
}

void up17_var_end( PHB_HVAR var )
{
   unsigned long id = declarations ? remove_link( &declarations, var ) : 0;
   if( id )
      up17_event( "decl-end\t%lu", id );
}

/* Session-local handles only. Never dereference an expression after release. */
void hbci_step( PHB_EXPR expr, const char * phase, PHB_EXPR related )
{
   UP17_LINK * item = find( expressions, expr );
   if( item && item->site && item->role != 'B' )
   {
      UP17_LINK * peer = related ? find( expressions, related ) : NULL;
      char literal[ 129 ] = "-";
      if( expr->ExprType == HB_ET_STRING && expr->nLength <= 64 && ! strcmp( phase, "reduce-out" ) )
         hex( literal, expr->value.asString.string, expr->nLength );
      ++transitions;
      up17_event( "transition\t%s\t%lu\t%lu\t%lu\t%s\t%d\t%s\t%lu\t%s",
                  session, item->id, item->parent, item->site, phase,
                  ( int ) expr->ExprType, up17_hex( hb_compExprDescription( expr ) ),
                  peer && peer->role != 'B' ? peer->id : 0, literal );
   }
}

static UP17_LINK * register_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   if( site && up17_enabled() )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      UP17_LINK * entry = add( &expressions, expr );
      if( entry )
      {
         entry->site = site;
         entry->parent = frame ? frame->id : 0;
         up17_event( "expr\t%lu\t%lu\t%lu", entry->id, frame ? frame->id : 0, site );
         hbci_step( expr, "create", NULL );
         return entry;
      }
   }
   return NULL;
}


/* Observe parser nodes while they are live. The extra registrations have
 * no identifier-resolution obligation of their own. */
PHB_EXPR hbci_node( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   if( expr && site && up17_enabled() && ! preview && ! find( expressions, expr ) )
   {
      UP17_LINK * node = register_expr( HB_COMP_PARAM, expr, site );
      if( node )
      {
         ++relations;
         up17_event( "structural\t%lu", node->id );
      }
   }
   return expr;
}

static void hbci_edge( const char * role, UP17_LINK * parent, PHB_EXPR expr, unsigned long position )
{
   UP17_LINK * child = find( expressions, expr );
   if( parent && child && child->role != 'B' && parent->parent == child->parent )
   {
      ++relations;
      up17_event( "edge\t%s\t%lu\t%lu\t%lu\t%lu\t%lu", role, parent->id,
                  child->id, child->parent, child->site, position );
   }
}

static void hbci_operands( PHB_EXPR expr )
{
   if( expr && expr->ExprType == HB_EO_PLUS )
   {
      UP17_LINK * node = find( expressions, expr );
      hbci_edge( "left", node, expr->value.asOperator.pLeft, 0 );
      hbci_edge( "right", node, expr->value.asOperator.pRight, 0 );
   }
}

PHB_EXPR hbci_binary( HB_COMP_DECL, PHB_EXPR expr, unsigned long site, unsigned long left, unsigned long right )
{
   if( up17_enabled() && expr->ExprType == HB_EO_ASSIGN )
   {
      UP17_LINK * node = find( expressions, hbci_node( HB_COMP_PARAM, expr, site ) );
      PHB_EXPR lhs = hbci_node( HB_COMP_PARAM, expr->value.asOperator.pLeft, left );
      PHB_EXPR rhs = hbci_node( HB_COMP_PARAM, expr->value.asOperator.pRight, right );
      hbci_edge( "receiver", node, lhs, 0 );
      hbci_edge( "assigned", node, rhs, 0 );
      hbci_operands( rhs );
   }
   return expr;
}

void hbci_return( HB_COMP_DECL, PHB_EXPR expr, unsigned long site, unsigned long keyword )
{
   if( up17_enabled() )
   {
      UP17_LINK * owner = owner_for( HB_COMP_PARAM->functions.pLast );
      UP17_LINK * node = find( expressions, hbci_node( HB_COMP_PARAM, expr, site ) );
      if( owner && node && node->role != 'B' && node->parent == owner->id && keyword )
      {
         ++relations;
         hbci_operands( expr );
         up17_event( "returned\t%lu\t%lu\t%lu\t%lu", owner->id, node->id, node->site, keyword );
      }
   }
}

void hbci_formal( PHB_HFUNC function, PHB_HVAR var )
{
   UP17_LINK * entry = find( declarations, var );
   UP17_LINK * owner = find( owners, function );
   if( entry && owner && owner->role == 'F' )
   {
      ++relations;
      up17_event( "formal\t%lu\t%lu\t%u", entry->parent, entry->id, ( unsigned ) function->wParamCount );
   }
}

void hbci_dispatch( PHB_EXPR call, unsigned long arity, HB_BOOL macro, const char * role )
{
   UP17_LINK * node = find( expressions, call );
   if( node && node->role == 'C' )
   {
      node->arguments = arity ? call->value.asFunCall.pParms : NULL;
      ++relations;
      up17_event( "dispatch\t%lu\t%lu\t%d\t%s", node->id, arity, ( int ) macro, role );
   }
}

/* Only the live invocation of HB_EXPR_USE owns this list. Clear it
 * on both normal return and early deallocation. Never pick by order. */
void hbci_arguments_end( PHB_EXPR call )
{
   UP17_LINK * node = find( expressions, call );
   if( node )
      node->arguments = NULL;
}

void hbci_push( PHB_EXPR list, PHB_EXPR expr, unsigned long ordinal )
{
   UP17_LINK * node, * owner = NULL;
   for( node = expressions; node; node = node->next )
      if( node->role == 'C' && node->arguments == list )
      {
         if( owner )
            return;
         owner = node;
      }
   if( owner )
      hbci_edge( "push", owner, expr, ordinal );
}

PHB_EXPR up17_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   UP17_LINK * entry = register_expr( HB_COMP_PARAM, expr, site );
   if( entry )
      entry->name = expr->value.asSymbol.name;
   return expr;
}

static const char * hbci_argument_role( PHB_EXPR arg )
{
   return arg->ExprType == HB_ET_FUNREF ? "function_ref" :
                          arg->ExprType == HB_ET_CODEBLOCK ? "codeblock" :
                          arg->ExprType == HB_ET_NONE ? "omitted" :
                          arg->ExprType == HB_ET_NIL ? "nil" :
                          arg->ExprType == HB_ET_VARREF || arg->ExprType == HB_ET_REFERENCE ? "reference" :
                          arg->ExprType == HB_ET_ARGLIST && arg->value.asList.reference ? "variadic" : "expression";
}

PHB_EXPR up18_call( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   UP17_LINK * entry = register_expr( HB_COMP_PARAM, expr, site );
   if( entry )
   {
      hbci_step( expr, "call", NULL );
      if( expr->ExprType == HB_ET_FUNCALL &&
          expr->value.asFunCall.pFunName->ExprType == HB_ET_FUNNAME )
      {
         PHB_EXPR list = expr->value.asFunCall.pParms;
         entry->role = 'C';
         if( list && list->ExprType == HB_ET_ARGLIST )
         {
            PHB_EXPR arg;
            unsigned long position = 0;
            for( arg = list->value.asList.pExprList; arg; arg = arg->pNext )
            {
               ++relations;
               up17_event( "input\t%lu\t%lu\t%s", entry->id, ++position, hbci_argument_role( arg ) );
               hbci_edge( "argument", entry, arg, position );
               hbci_operands( arg );
            }
         }
         entry->name = expr->value.asFunCall.pFunName->value.asSymbol.name;
      }
   }
   return expr;
}

void up18_funref( PHB_EXPR call, PHB_EXPR ref )
{
   UP17_LINK * entry = expressions ? find( expressions, call ) : NULL;
   if( entry && entry->role == 'C' )
   {
      entry->key = ref;
      hbci_step( ref, "function-ref", NULL );
      entry->role = 'F';
      entry->name = ref->value.asSymbol.name;
   }
}

void up17_expr_end( PHB_EXPR expr )
{
   UP17_LINK * entry = expressions ? find( expressions, expr ) : NULL;
   UP17_LINK * node;
   for( node = expressions; node; node = node->next )
      if( node->arguments == expr )
         node->arguments = NULL;
   if( entry )
   {
      char role = entry->role;
      unsigned long id;
      if( role != 'B' && discarding )
         hbci_step( expr, discarding == 1 ? "discard-false" : "discard-true", NULL );
      up18_block_syntax_end( expr );
      id = remove_link( &expressions, expr );
      if( preview && discarding && role != 'B' )
      {
         ++eliminated;
         up17_event( "eliminated\t%lu", id );
      }
      if( role != 'B' )
         up17_event( "retire\t%lu", id );
   }
}

PHB_EXPR up18_mark( PHB_EXPR expr, char role )
{
   UP17_LINK * occurrence = expressions ? find( expressions, expr ) : NULL;
   if( occurrence && ( role != 'M' || ! occurrence->role ) )
      occurrence->role = role;
   return expr;
}

void up18_rewrite( PHB_EXPR left, PHB_EXPR read )
{
   UP17_LINK * target = expressions ? find( expressions, left ) : NULL;
   UP17_LINK * source = expressions ? find( expressions, read ) : NULL;
   if( target )
   {
      if( target->role != 'I' )
         target->role = 'W';
      if( source )
         up17_event( "rewrite\t%lu\t%lu", target->id, source->id );
   }
}

void up17_resolved( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var, int slot, int scope, char access )
{
   UP17_LINK * occurrence, * declaration, * frame, * captured = NULL;
   unsigned long target = 0;
   if( ! expr || ! up17_enabled() || ( occurrence = find( expressions, expr ) ) == NULL )
      return;

   frame = owner_for( HB_COMP_PARAM->functions.pLast );
   declaration = find( declarations, var );
   if( scope == HB_VS_CBLOCAL_VAR )
   {
      captured = find( captures, var );
      if( captured )
         target = captured->site;
   }
   else if( declaration && ( scope == HB_VS_LOCAL_VAR || scope == HB_VS_STATIC_VAR ||
                             scope == HB_VS_GLOBAL_STATIC ) )
      target = declaration->id;

   if( target && frame && expr->value.asSymbol.name == occurrence->name )
   {
      char emitted = access;
      if( access == 'Q' )
         access = 'U';
      else if( occurrence->role == 'I' || occurrence->role == 'W' )
         access = occurrence->role;
      else if( occurrence->role == 'M' )
         access = 'M';
      else if( access == 'A' && occurrence->role != 'A' )
         access = 'U';
      ++bindings;
      up17_event( "bind\t%lu\t%lu\t%d\t%c\t%c\t%lu\t%lu\t%d",
                  occurrence->id, target, slot, access, emitted, frame->id,
                  captured ? captured->id : 0, scope );
   }
   else
      up17_event( "outside\t%lu\t%d\t%c\t%s", occurrence->id, scope, access,
                  up17_hex( var && ( scope == HB_VS_LOCAL_FIELD || scope == HB_VS_GLOBAL_FIELD ) ? var->szAlias : NULL ) );
}

/* Report argument expressions from the official compiler tree before push.
 * The callee's behavior and subsequent value flow are separate facts. */
static void up18_call_arguments( PHB_EXPR call )
{
   PHB_EXPR list = call->value.asFunCall.pParms;
   HB_SIZE ordinal = 0;
   PHB_EXPR arg;

   if( ! list || list->ExprType != HB_ET_ARGLIST )
      return;
   for( arg = list->value.asList.pExprList; arg; arg = arg->pNext )
   {
      UP17_LINK * entry = find( expressions, arg );
      const char * role = hbci_argument_role( arg );
      ++ordinal;
      up17_event( "call-argument\t%" HB_PFS "u\t%s\t%lu", ordinal, role,
                  entry ? entry->site : 0 );
   }
}

void up18_selected( HB_COMP_DECL, PHB_EXPR expr, PHB_HSYMBOL symbol, HB_USHORT slot )
{
   UP17_LINK * occurrence, * frame, * selected;
   if( ! expr || ! up17_enabled() || ( occurrence = find( expressions, expr ) ) == NULL ||
       ( occurrence->role != 'C' && occurrence->role != 'F' ) ||
       occurrence->name != ( occurrence->role == 'C' ?
          expr->value.asFunCall.pFunName->value.asSymbol.name : expr->value.asSymbol.name ) )
      return;
   frame = owner_for( HB_COMP_PARAM->functions.pLast );
   if( ! frame )
      return;
   selected = find( symbols, symbol );
   if( ! selected )
   {
      selected = add( &symbols, symbol );
      if( selected )
         up17_event( "symbol\t%lu\t%s", selected->id, up17_hex( symbol->szName ) );
   }
   if( selected )
   {
      PHB_HFUNC function = HB_COMP_PARAM->functions.pLast;
      up17_event( "invoke\t%lu\t%lu\t%lu\t%c\t%" HB_PFS "u", occurrence->id, selected->id,
                  frame->id, occurrence->role, function->nPCodePos );
      if( occurrence->role == 'C' )
      {
         UP18_PCODE * position = ( UP18_PCODE * ) calloc( 1, sizeof( *position ) );
         up18_call_arguments( expr );
         if( ! position )
            failed = HB_TRUE;
         else
         {
            position->function = function;
            position->expression = occurrence->id;
            position->symbol = selected->id;
            position->owner = frame->id;
            position->initial = position->current = function->nPCodePos;
            position->slot = slot;
            position->next = call_positions;
            call_positions = position;
         }
      }
   }
}

void up18_pcode_noops( PHB_HFUNC function, const HB_SIZE * removed, HB_SIZE count )
{
   UP18_PCODE * p;
   for( p = call_positions; p; p = p->next )
   {
      if( p->function == function && ! p->removed )
      {
         HB_SIZE i = 0;
         while( i < count && removed[ i ] < p->current )
            ++i;
         p->removed = i < count && removed[ i ] - p->current < 3;
         p->current -= i;
         if( p->embedded && ! p->block_location_lost )
         {
            i = 0;
            while( i < count && removed[ i ] < p->block_base )
               ++i;
            p->block_base -= i;
         }
      }
   }
}

void up18_pcode_shift( PHB_HFUNC function, HB_SIZE start, HB_SIZE removed, HB_SIZE inserted )
{
   UP18_PCODE * p;
   for( p = call_positions; p; p = p->next )
   {
      if( p->function != function || p->removed )
         continue;
      if( p->embedded && ! p->block_location_lost && p->block_base >= start )
      {
         if( p->block_base - start < removed )
            p->block_location_lost = HB_TRUE;
         else
            p->block_base = p->block_base - removed + inserted;
      }
      if( p->current >= start )
      {
         if( p->current - start < removed )
            p->removed = HB_TRUE;
         else
            p->current = p->current - removed + inserted;
      }
   }
}

void up46_pcode_embed( PHB_HFUNC block, PHB_HFUNC parent )
{
   UP18_PCODE * p;
   for( p = call_positions; p; p = p->next )
   {
      if( p->function == block && ! p->removed )
      {
         p->function = parent;
         p->block_base = parent->nPCodePos + ( p->embedded ? p->block_base : 0 );
         p->current += parent->nPCodePos;
         p->embedded = HB_TRUE;
      }
   }
}

/* Export the post-optimizer instruction boundaries from the official decoder.
 * Operands are in the VM's coordinate system. Unknown stack effects are explicit. */
static void up56_instructions( PHB_HFUNC function )
{
   UP17_LINK * owner = find( owners, function );
   HB_SIZE offset, slot = 0;
   PHB_HVAR var;
   if( ! owner )
      return;
   up17_event( "value-frame\t%lu\t%u\t%u\t%u", owner->id,
               ( unsigned int ) function->wParamCount, ( unsigned int ) function->fVParams,
               ( unsigned int ) ( ( function->funFlags & HB_FUNF_USES_LOCAL_PARAMS ) != 0 ) );
   for( var = function->pLocals; var; var = var->pNext )
   {
      ++slot;
      up17_event( "value-local\t%lu\t%" HB_PFS "u\t%s", owner->id, slot, up17_hex( var->szName ) );
   }
   for( offset = 0; offset < function->nPCodePos; )
   {
      const HB_BYTE * code = function->pCode + offset;
      HB_ISIZ size = hb_compPCodeSize( function, offset );
      if( size <= 0 || ( HB_SIZE ) size > function->nPCodePos - offset )
      {
         failed = HB_TRUE;
         return;
      }
      up17_event( "instruction\t%lu\t%" HB_PFS "u\t%" HB_PFS "u\t%u",
                  owner->id, offset, offset + ( HB_SIZE ) size, ( unsigned int ) code[ 0 ] );
      offset += ( HB_SIZE ) size;
   }
}

void up18_pcode_end( PHB_HFUNC function )
{
   UP18_PCODE ** link = &call_positions;
   if( up17_enabled() )
      up56_instructions( function );
   while( *link )
   {
      UP18_PCODE * p = *link;
      if( p->function != function )
      {
         link = &p->next;
         continue;
      }
      if( ! p->removed && p->current <= function->nPCodePos && function->nPCodePos - p->current >= 3 )
      {
         const HB_BYTE * code = function->pCode + p->current;
         if( code[ 0 ] == HB_P_PUSHFUNCSYM && HB_PCODE_MKUSHORT( code + 1 ) == p->slot &&
             ! p->block_location_lost )
            up17_event( "pcode-final\t%lu\t%lu\t%lu\t%" HB_PFS "u\t%" HB_PFS "u\t%" HB_PFS "u",
                        p->expression, p->symbol, p->owner, p->initial, p->current, p->block_base );
      }
      *link = p->next;
      free( p );
   }
}

void up18_symbols_end( void )
{
   while( symbols )
   {
      PHB_HSYMBOL symbol = ( PHB_HSYMBOL ) symbols->key;
      UP17_LINK * owner = find( owners, symbol->pFunc );
      unsigned long id = remove_link( &symbols, symbol );
      up17_event( "symbol-end\t%lu\t%lu\t%d", id,
                  owner && owner->role == 'F' && ( symbol->cScope & HB_FS_LOCAL ) ? owner->id : 0,
                  symbol->pFunc != NULL );
   }
}

void up17_module( const char * path )
{
   if( up17_enabled() )
      up17_event( "module\t%s", up17_hex( path ) );
}

void up19_emit_symbol( PHB_HSYMBOL symbol, unsigned int slot )
{
   UP17_LINK * selected = symbols ? find( symbols, symbol ) : NULL;
   if( ! selected && up17_enabled() && symbol->pFunc && ( symbol->cScope & HB_FS_LOCAL ) )
   {
      UP17_LINK * owner = find( owners, symbol->pFunc );
      if( owner && owner->role == 'F' )
      {
         selected = add( &symbols, symbol );
         if( selected )
            up17_event( "symbol\t%lu\t%s", selected->id, up17_hex( symbol->szName ) );
      }
   }
   if( selected )
   {
      UP17_LINK * routine = find( owners, symbol->pFunc );
      if( routine && routine->role == 'F' )
      {
         ++relations;
         up17_event( "provider\t%lu\t%lu", selected->id, routine->id );
      }
      up17_event( "table-slot\t%lu\t%u\t%d\t%d", selected->id, slot,
                  ( symbol->cScope & HB_FS_DEFERRED ) != 0, ( symbol->cScope & HB_FS_LOCAL ) != 0 );
   }
}

static PHB_EXPR message_expr;

PHB_EXPR up19_site( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   register_expr( HB_COMP_PARAM, expr, site );
   return expr;
}

void up19_message_expr( HB_COMP_DECL, PHB_EXPR expr, const char * name,
                        HB_BOOL object, HB_BOOL setter )
{
   message_expr = expr;
   if( setter )
      hb_compGenMessageData( name, object, HB_COMP_PARAM );
   else
      hb_compGenMessage( name, object, HB_COMP_PARAM );
   message_expr = NULL;
}

void up19_message( HB_COMP_DECL, const char * name, HB_USHORT slot, HB_BOOL object )
{
   if( up17_enabled() )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      UP17_LINK * origin = message_expr ? find( expressions, message_expr ) : NULL;
      if( frame )
      {
         PHB_EXPR receiver = message_expr ? message_expr->value.asMessage.pObject : NULL;
         PHB_EXPR fun = receiver && receiver->ExprType == HB_ET_FUNCALL ?
                        receiver->value.asFunCall.pFunName : NULL;
         const char * receiver_name = fun && fun->ExprType == HB_ET_FUNNAME ?
                                      fun->value.asSymbol.name : "";
         const char * receiver_kind = ! receiver ? "implicit" :
                                       receiver->ExprType == HB_ET_SELF ? "self" :
                                       fun ? "call-result" : "expression";
         if( origin )
            hbci_step( message_expr, "message", receiver );
         up17_event( "message\t%lu\t%u\t%d\t%s\t%lu\t0\t", frame->id,
                     ( unsigned int ) slot, object != 0, up17_hex( name ? name : "" ),
                     origin ? origin->site : 0 );
         up17_event( "message-receiver\t%s\t%s", receiver_kind, up17_hex( receiver_name ) );
      }
   }
}

void up33_dynamic_decl( PHB_HFUNC owner, unsigned long site, int scope, const char * name )
{
   UP17_LINK * frame;
   if( site && up17_enabled() && ( frame = owner_for( owner ) ) != NULL &&
       scope != HB_VSCOMP_LOCAL && scope != HB_VSCOMP_STATIC && scope != HB_VSCOMP_PARAMETER )
      up17_event( "variable-declaration\t%lu\t%lu\t%d\t%s", frame->id, site, scope, up17_hex( name ) );
}

static PHB_EXPR aliased_expr;

void up34_alias_begin( PHB_EXPR expr )
{
   if( up17_enabled() )
      aliased_expr = expr;
}

void up34_alias_end( void )
{
   aliased_expr = NULL;
}

void up34_alias_opcode( HB_COMP_DECL, HB_BYTE opcode, const char * name )
{
   if( aliased_expr )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      PHB_EXPR alias = aliased_expr->value.asAlias.pAlias;
      UP17_LINK * var_site = find( expressions, aliased_expr->value.asAlias.pVar );
      const char * kind = "alias_observed";
      if( frame )
         up17_event( "alias-access\t%lu\t%lu\t%s\t%s\t%s\t%s\t%jd\t%u",
                     frame->id, var_site ? var_site->site : 0, kind, up17_hex( name ),
                     up17_hex( alias->ExprType == HB_ET_ALIAS ? alias->value.asSymbol.name : "" ),
                     alias->ExprType == HB_ET_NUMERIC ? "number" :
                     alias->ExprType == HB_ET_ALIAS ? "name" : "expression",
                     ( intmax_t ) ( alias->ExprType == HB_ET_NUMERIC ? alias->value.asNum.val.l : 0 ),
                     ( unsigned int ) opcode );
   }
}

/* The PP still owns the exact span it is about to replace. */
void hbci_match( unsigned long expansion, PHB_PP_TOKEN first, PHB_PP_TOKEN end )
{
   if( up17_enabled() && ! preview )
   {
      PHB_PP_TOKEN token;
      for( token = first; token && token != end; token = token->pNext )
      {
         unsigned long origin = up18_pp_origin( token );
         if( origin )
         {
            ++relations;
            up17_event( "matched-input\t%lu\t%lu", expansion, origin );
         }
      }
   }
}

void hbci_member( HB_COMP_DECL, unsigned long token )
{
   if( up17_enabled() && ! preview && token && HB_COMP_PARAM->pLastMethod )
   {
      ++relations;
      up17_event( "member\t%lu\t%s\t%s", token,
                  up17_hex( HB_COMP_PARAM->pLastClass->szName ),
                  up17_hex( HB_COMP_PARAM->pLastMethod->szName ) );
   }
}

/* ObjectMethod has just attached pParms. No evaluation or method lookup. */
void hbci_send( PHB_EXPR send )
{
   if( up17_enabled() && ! preview )
   {
      UP17_LINK * parent = find( expressions, send );
      PHB_EXPR list = send->value.asMessage.pParms;
      if( parent && list && list->ExprType == HB_ET_ARGLIST )
      {
         UP17_LINK * receiver = find( expressions, send->value.asMessage.pObject );
         PHB_EXPR arg;
         unsigned long pos = 0;
         ++relations;
         up17_event( "send\t%lu\t%lu", parent->id,
                     receiver && receiver->role != 'B' && receiver->parent == parent->parent ? receiver->id : 0 );
         for( arg = list->value.asList.pExprList; arg; arg = arg->pNext )
         {
            UP17_LINK * child = find( expressions, arg );
            char literal[ 513 ] = "-";
            hbci_operands( arg );
            if( arg->ExprType == HB_ET_STRING && arg->nLength <= 256 )
               hex( literal, arg->value.asString.string, arg->nLength );
            ++relations;
            up17_event( "send-input\t%lu\t%lu\t%s\t%lu\t%s", parent->id, ++pos,
                        hbci_argument_role( arg ),
                        child && child->role != 'B' && child->parent == parent->parent ? child->id : 0,
                        literal );
         }
      }
   }
}
