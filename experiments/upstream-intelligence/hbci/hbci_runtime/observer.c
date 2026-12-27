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

void up17_start( void )
{
   const char * path = getenv( "UP18B_EVENTS" );
   const char * run = getenv( "UP18B_RUN" );

   if( path && run && strlen( run ) == 32 && strspn( run, "0123456789abcdef" ) == 32 )
   {
      stream = fopen( path, "wb" );
      up17_event( "begin\t9\t%s\tcompiler-prg", run );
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

void up17_owner_end( PHB_HFUNC owner )
{
   unsigned long id = owners ? remove_link( &owners, owner ) : 0;
   UP18_PCODE ** link = &call_positions;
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

static UP17_LINK * register_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   if( site && up17_enabled() )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      UP17_LINK * entry = add( &expressions, expr );
      if( entry )
      {
         entry->site = site;
         up17_event( "expr\t%lu\t%lu\t%lu", entry->id, frame ? frame->id : 0, site );
         return entry;
      }
   }
   return NULL;
}

PHB_EXPR up17_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   UP17_LINK * entry = register_expr( HB_COMP_PARAM, expr, site );
   if( entry )
      entry->name = expr->value.asSymbol.name;
   return expr;
}

PHB_EXPR up18_call( HB_COMP_DECL, PHB_EXPR expr, unsigned long site )
{
   UP17_LINK * entry = register_expr( HB_COMP_PARAM, expr, site );
   if( entry )
   {
      if( expr->ExprType == HB_ET_FUNCALL &&
          expr->value.asFunCall.pFunName->ExprType == HB_ET_FUNNAME )
      {
         entry->role = 'C';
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
      entry->role = 'F';
      entry->name = ref->value.asSymbol.name;
   }
}

void up17_expr_end( PHB_EXPR expr )
{
   UP17_LINK * entry = expressions ? find( expressions, expr ) : NULL;
   if( entry )
   {
      char role = entry->role;
      unsigned long id;
      up18_block_syntax_end( expr );
      id = remove_link( &expressions, expr );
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
      const char * role = arg->ExprType == HB_ET_FUNREF ? "function_ref" :
                          arg->ExprType == HB_ET_CODEBLOCK ? "codeblock" :
                          arg->ExprType == HB_ET_NONE ? "omitted" :
                          arg->ExprType == HB_ET_NIL ? "nil" :
                          arg->ExprType == HB_ET_VARREF || arg->ExprType == HB_ET_REFERENCE ? "reference" :
                          arg->ExprType == HB_ET_ARGLIST && arg->value.asList.reference ? "variadic" : "expression";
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
      const char * operation = "unsupported";
      long operand = 0;
      if( size <= 0 || ( HB_SIZE ) size > function->nPCodePos - offset )
      {
         failed = HB_TRUE;
         return;
      }
      switch( code[ 0 ] )
      {
         case HB_P_MESSAGE:
            operation = "symbol";
            break;
         case HB_P_SENDSHORT:
            operation = "send";
            operand = code[ 1 ];
            break;
         case HB_P_SEND:
            operation = "send";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_ARRAYGEN:
         case HB_P_HASHGEN:
            operation = code[ 0 ] == HB_P_ARRAYGEN ? "array" : "hash";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_ARRAYPUSH:
            operation = "element";
            break;
         case HB_P_ARRAYPOP:
            operation = "mutate";
            break;
         case HB_P_PUSHSTATIC:
         case HB_P_POPSTATIC:
            operation = code[ 0 ] == HB_P_PUSHSTATIC ? "static_read" : "static_write";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_PUSHFIELD:
         case HB_P_PUSHVARIABLE:
         case HB_P_PUSHMEMVAR:
            operation = "dynamic_read";
            break;
         case HB_P_POPFIELD:
         case HB_P_POPVARIABLE:
         case HB_P_POPMEMVAR:
            operation = "dynamic_write";
            break;
         case HB_P_LINE:
            operation = "line";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_FRAME:
         case HB_P_VFRAME:
         case HB_P_LARGEFRAME:
         case HB_P_LARGEVFRAME:
         case HB_P_MODULENAME:
         case HB_P_LOCALNAME:
         case HB_P_NOOP:
         case HB_P_SFRAME:
            operation = "metadata";
            break;
         case HB_P_PUSHNIL:
         case HB_P_PUSHLONGLONG:
         case HB_P_PUSHDOUBLE:
         case HB_P_PUSHSTR:
         case HB_P_PUSHSTRSHORT:
         case HB_P_PUSHSTRLARGE:
         case HB_P_TRUE:
         case HB_P_FALSE:
         case HB_P_ZERO:
         case HB_P_PUSHDATE:
         case HB_P_PUSHTIMESTAMP:
            operation = "literal";
            break;
         case HB_P_PUSHBYTE:
            operation = "literal";
            operand = ( signed char ) code[ 1 ];
            break;
         case HB_P_PUSHINT:
            operation = "literal";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_PUSHLONG:
            operation = "literal";
            operand = HB_PCODE_MKLONG( code + 1 );
            break;
         case HB_P_ONE:
            operation = "literal";
            operand = 1;
            break;
         case HB_P_PLUS:
         case HB_P_MINUS:
         case HB_P_MULT:
         case HB_P_DIVIDE:
         case HB_P_MODULUS:
         case HB_P_POWER:
         case HB_P_EQUAL:
         case HB_P_EXACTLYEQUAL:
         case HB_P_NOTEQUAL:
         case HB_P_LESS:
         case HB_P_LESSEQUAL:
         case HB_P_GREATER:
         case HB_P_GREATEREQUAL:
         case HB_P_AND:
         case HB_P_OR:
         case HB_P_INSTRING:
            operation = "binary";
            break;
         case HB_P_NEGATE:
         case HB_P_NOT:
         case HB_P_INC:
         case HB_P_DEC:
            operation = "unary";
            break;
         case HB_P_PUSHBLOCK:
         case HB_P_PUSHBLOCKSHORT:
         case HB_P_PUSHBLOCKLARGE:
            operation = "block";
            break;
         case HB_P_PUSHSYM:
         case HB_P_PUSHSYMNEAR:
            operation = "symbol";
            break;
         case HB_P_PUSHLOCAL:
            operation = "read";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_PUSHLOCALNEAR:
            operation = "read";
            operand = ( signed char ) code[ 1 ];
            break;
         case HB_P_POPLOCAL:
            operation = "write";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_POPLOCALNEAR:
            operation = "write";
            operand = ( signed char ) code[ 1 ];
            break;
         case HB_P_LOCALADDINT:
         case HB_P_LOCALINC:
         case HB_P_LOCALDEC:
            operation = "update";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_LOCALNEARADDINT:
            operation = "update";
            operand = code[ 1 ];
            break;
         case HB_P_LOCALINCPUSH:
            operation = "update_push";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_PUSHLOCALREF:
            operation = "reference";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_PUSHFUNCSYM:
            operation = "call_symbol";
            break;
         case HB_P_FUNCTION:
            operation = "call";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_FUNCTIONSHORT:
            operation = "call";
            operand = code[ 1 ];
            break;
         case HB_P_DO:
            operation = "procedure";
            operand = HB_PCODE_MKUSHORT( code + 1 );
            break;
         case HB_P_DOSHORT:
            operation = "procedure";
            operand = code[ 1 ];
            break;
         case HB_P_RETVALUE:
            operation = "return";
            break;
         case HB_P_ENDPROC:
            operation = "end";
            break;
         case HB_P_POP:
            operation = "discard";
            break;
         case HB_P_DUPLICATE:
            operation = "duplicate";
            break;
         case HB_P_FUNCPTR:
            operation = "function_ref";
            break;
         case HB_P_JUMPFALSENEAR:
         case HB_P_JUMPTRUENEAR:
            operation = "branch";
            operand = ( signed char ) code[ 1 ];
            break;
         case HB_P_JUMPFALSE:
         case HB_P_JUMPTRUE:
            operation = "branch";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_JUMPFALSEFAR:
         case HB_P_JUMPTRUEFAR:
            operation = "branch";
            operand = HB_PCODE_MKINT24( code + 1 );
            break;
         case HB_P_JUMPNEAR:
            operation = "jump";
            operand = ( signed char ) code[ 1 ];
            break;
         case HB_P_JUMP:
            operation = "jump";
            operand = HB_PCODE_MKSHORT( code + 1 );
            break;
         case HB_P_JUMPFAR:
            operation = "jump";
            operand = HB_PCODE_MKINT24( code + 1 );
            break;
      }
      up17_event( "value-insn\t%lu\t%" HB_PFS "u\t%" HB_PFS "u\t%u\t%s\t%ld",
                  owner->id, offset, offset + ( HB_SIZE ) size, ( unsigned int ) code[ 0 ],
                  operation, operand );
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
      up17_event( "table-slot\t%lu\t%u\t%d\t%d", selected->id, slot,
                  ( symbol->cScope & HB_FS_DEFERRED ) != 0, ( symbol->cScope & HB_FS_LOCAL ) != 0 );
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

static void class_operands( const char * selector, PHB_EXPR arg )
{
   PHB_EXPR value, element;
   unsigned int position, index = 0;
   const char * role;
   if( strcmp( selector, "NEW" ) == 0 )
   {
      position = 1;
      role = "base-reference";
   }
   else if( strcmp( selector, "ADDMULTIDATA" ) == 0 || strcmp( selector, "ADDMULTICLSDATA" ) == 0 )
   {
      position = 3;
      role = "data-name";
   }
   else
      return;
   for( value = arg; value && position; --position )
      value = value->pNext;
   if( value && value->ExprType == HB_ET_ARRAY )
   {
      for( element = value->value.asList.pExprList; element; element = element->pNext, ++index )
      {
         if( role[ 0 ] == 'b' && element->ExprType == HB_ET_FUNREF )
            up17_event( "message-operand\t%s\t%u\t%s", role, index, up17_hex( element->value.asSymbol.name ) );
         if( role[ 0 ] == 'd' && element->ExprType == HB_ET_STRING &&
             strlen( element->value.asString.string ) == element->nLength )
            up17_event( "message-operand\t%s\t%u\t%s", role, index, up17_hex( element->value.asString.string ) );
      }
   }
}

void up19_message( HB_COMP_DECL, const char * name, HB_USHORT slot, HB_BOOL object )
{
   if( up17_enabled() )
   {
      UP17_LINK * frame = owner_for( HB_COMP_PARAM->functions.pLast );
      UP17_LINK * origin = message_expr ? find( expressions, message_expr ) : NULL;
      PHB_EXPR params = message_expr ? message_expr->value.asMessage.pParms : NULL;
      PHB_EXPR arg = params && params->ExprType == HB_ET_ARGLIST ?
                     params->value.asList.pExprList : NULL;
      UP17_LINK * reference = arg && arg->pNext && arg->pNext->ExprType == HB_ET_FUNREF ?
                              find( expressions, arg->pNext ) : NULL;
      const char * label = arg && arg->ExprType == HB_ET_STRING &&
                           arg->nLength <= HB_SYMBOL_NAME_LEN &&
                           strlen( arg->value.asString.string ) == arg->nLength ?
                           arg->value.asString.string : "";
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
         PHB_EXPR scope = arg && arg->pNext ? arg->pNext->pNext : NULL;
         up17_event( "message\t%lu\t%u\t%d\t%s\t%lu\t%lu\t%s", frame->id,
                     ( unsigned int ) slot, object != 0, up17_hex( name ? name : "" ),
                     origin ? origin->site : 0, reference && reference->role == 'F' ? reference->id : 0,
                     up17_hex( label ) );
         up17_event( "message-receiver\t%s\t%s", receiver_kind, up17_hex( receiver_name ) );
         if( name && arg )
         {
            class_operands( name, arg );
            if( ( strcmp( name, "ADDMETHOD" ) == 0 || strcmp( name, "ADDINLINE" ) == 0 ||
                  strcmp( name, "ADDMULTIDATA" ) == 0 || strcmp( name, "ADDMULTICLSDATA" ) == 0 ) &&
                scope && scope->ExprType == HB_ET_NUMERIC && scope->value.asNum.NumType == HB_ET_LONG )
               up17_event( "message-scope\t%jd", ( intmax_t ) scope->value.asNum.val.l );
         }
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
      const char * kind;
      switch( opcode )
      {
         case HB_P_PUSHMEMVAR: case HB_P_POPMEMVAR: case HB_P_PUSHMEMVARREF: kind = "memvar"; break;
         case HB_P_PUSHFIELD: case HB_P_POPFIELD: kind = "current_field"; break;
         case HB_P_PUSHALIASEDFIELD: case HB_P_POPALIASEDFIELD: kind = "aliased_field"; break;
         case HB_P_PUSHALIASEDVAR: case HB_P_POPALIASEDVAR: kind = "computed_alias"; break;
         default: return;
      }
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
