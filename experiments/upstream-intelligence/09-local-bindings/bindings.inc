#include "bindings.h"

typedef struct UP09_ENTRY
{
   const void * object;
   unsigned long id;
   struct UP09_ENTRY * next;
} UP09_ENTRY;

static UP09_ENTRY * up09_functions, * up09_locals, * up09_expressions;
static unsigned long up09_declaration_id, up09_expression_id;

static FILE * up09_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP09_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

static unsigned long up09_id( UP09_ENTRY * entry, const void * object )
{
   for( ; entry; entry = entry->next )
      if( entry->object == object )
         return entry->id;
   return 0;
}

static void up09_remember( UP09_ENTRY ** list, const void * object, unsigned long id )
{
   UP09_ENTRY * entry = ( UP09_ENTRY * ) malloc( sizeof( *entry ) );
   if( ! entry )
      exit( EXIT_FAILURE );
   if( up09_id( *list, object ) )
   {
      fprintf( stderr, "observer identity collision in %s (%lu to %lu)\n",
               list == &up09_functions ? "function" : list == &up09_locals ? "variable" : "expression",
               up09_id( *list, object ), id );
      abort();
   }
   entry->object = object;
   entry->id = id;
   entry->next = *list;
   *list = entry;
}

static unsigned long up09_forget( UP09_ENTRY ** list, const void * object )
{
   while( *list )
   {
      UP09_ENTRY * entry = *list;
      if( entry->object == object )
      {
         unsigned long id = entry->id;
         *list = entry->next;
         free( entry );
         return id;
      }
      list = &entry->next;
   }
   return 0;
}

static void up09_retire_locals( PHB_HFUNC func )
{
   PHB_HVAR var;
   for( var = func->pLocals; var; var = var->pNext )
      up09_forget( &up09_locals, var );
}

static void up09_decl_event( HB_COMP_DECL, PHB_HFUNC func, unsigned long id,
                             PHB_HVAR var, int slot )
{
   if( id )
   {
      if( var && up09_id( up09_functions, func ) )
         up09_remember( &up09_locals, var, id );
      fprintf( up09_stream(), "insert\t%lu\t%lu\t%d\t%d\t%d\t%d\n", id,
               up09_id( up09_functions, func ), var != NULL, slot,
               var ? var->iDeclLine : 0, HB_COMP_PARAM->iErrorCount );
   }
}

PHB_EXPR up09_occurrence( HB_COMP_DECL, PHB_EXPR expr, unsigned long sequence )
{
   unsigned long id = ++up09_expression_id;
   up09_remember( &up09_expressions, expr, id );
   fprintf( up09_stream(), "expr\t%lu\t%lu\t%lu\n", id, sequence,
            up09_id( up09_functions, HB_COMP_PARAM->functions.pLast ) );
   return expr;
}

void up09_expr_end( PHB_EXPR expr, const char * site )
{
   unsigned long id = up09_forget( &up09_expressions, expr );
   if( id )
      fprintf( up09_stream(), "end\t%lu\t%s\n", id, site );
}

static void up09_resolved( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var,
                           int slot, int scope, const char * access )
{
   unsigned long id = up09_id( up09_expressions, expr );
   if( id )
   {
      PHB_HFUNC func = HB_COMP_PARAM->functions.pLast;
      unsigned long declaration = scope == HB_VS_LOCAL_VAR && up09_id( up09_functions, func )
                                  ? up09_id( up09_locals, var ) : 0;
      fprintf( up09_stream(), "resolve\t%lu\t%lu\t%lu\t%d\t%d\t%s\n", id,
               up09_id( up09_functions, func ), declaration, slot, scope, access );
   }
}

void up09_assign_fold( PHB_EXPR left, PHB_EXPR discarded_read )
{
   unsigned long write = up09_id( up09_expressions, left );
   unsigned long read = up09_id( up09_expressions, discarded_read );
   if( write || read )
      fprintf( up09_stream(), "fold\t%lu\t%lu\n", write, read );
}

void up09_local_addint( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var, int slot, int scope )
{
   up09_resolved( HB_COMP_PARAM, expr, var, slot, scope, "read-write" );
}
