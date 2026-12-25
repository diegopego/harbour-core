#include "observer.h"

/* Static and expression identities have separate lifetimes and namespaces. */
static UP09_ENTRY * up11_statics, * up11_initializers;
static unsigned long up11_static_id, up11_reference_id;
static struct
{
   PHB_HFUNC function;
   unsigned long expression;
   HB_SIZE start, end;
} up11_reference;

static FILE * up11_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP11_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

static void up11_insert( HB_COMP_DECL, PHB_HFUNC func, PHB_HVAR var,
                         unsigned long sequence, HB_USHORT position )
{
   unsigned long owner = up09_id( up09_functions, func );
   int filewide = func == HB_COMP_PARAM->pDeclFunc &&
                  ( func->funFlags & HB_FUNF_FILE_DECL ) != 0;
   if( sequence && ( filewide || owner ) )
   {
      unsigned long id = ++up11_static_id;
      up09_remember( &up11_statics, var, id );
      fprintf( up11_stream(), "static\t%lu\t%lu\t%lu\t%d\t%d\t%u\t%d\t%d\n",
               id, sequence, owner, filewide, HB_COMP_PARAM->iVarScope,
               ( unsigned ) position, func->iStaticsBase, HB_COMP_PARAM->iErrorCount );
   }
}

static void up11_retire( PHB_HVAR var )
{
   unsigned long id = up09_forget( &up11_statics, var );
   if( id )
      fprintf( up11_stream(), "retire\t%lu\n", id );
}

PHB_EXPR up11_initializer( PHB_EXPR expr, unsigned long sequence )
{
   if( sequence )
      up09_remember( &up11_initializers, expr, sequence );
   return expr;
}

static void up11_selected( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var,
                           int slot, int scope, const char * access )
{
   unsigned long id = up09_id( up11_statics, var );
   if( id )
   {
      PHB_HFUNC func = HB_COMP_PARAM->functions.pLast;
      unsigned long expression = up09_id( up09_expressions, expr );
      unsigned long initialization = up09_id( up11_initializers, expr );
      if( expression || initialization )
         fprintf( up11_stream(), "select\t%lu\t%lu\t%lu\t%lu\t%d\t%d\t%d\t%s\n",
                  id, expression, initialization, up09_id( up09_functions, func ),
                  func == HB_COMP_PARAM->pInitFunc, slot, scope, access );
   }
}

static void up11_emit_reference( HB_COMP_DECL, PHB_EXPR expr, HB_BYTE opcode )
{
   unsigned long id = up09_id( up09_expressions, expr );
   if( id )
   {
      PHB_HFUNC func = HB_COMP_PARAM->functions.pLast;
      up11_reference.function = func;
      up11_reference.expression = id;
      up11_reference.end = func->nPCodePos;
      up11_reference.start = func->nPCodePos - 3;
      fprintf( up11_stream(), "reference\t%lu\t%lu\t%lu\t%u\t%" HB_PFS "u\n",
               ++up11_reference_id, id, up09_id( up09_functions, func ),
               ( unsigned ) opcode, up11_reference.start );
   }
}

unsigned long up11_left_reference( HB_COMP_DECL, PHB_EXPR left, HB_SIZE begin )
{
   PHB_HFUNC func = HB_COMP_PARAM->functions.pLast;
   if( up11_reference.function == func && up11_reference.start >= begin &&
       up11_reference.end == func->nPCodePos &&
       up11_reference.expression == up09_id( up09_expressions, left ) )
      return up11_reference_id;
   return 0;
}

void up11_consume( HB_COMP_DECL, PHB_EXPR left, unsigned long receipt, HB_BYTE opcode )
{
   PHB_HFUNC func = HB_COMP_PARAM->functions.pLast;
   unsigned long expression = up09_id( up09_expressions, left );
   if( receipt && expression && opcode == HB_P_PLUSEQPOP )
      fprintf( up11_stream(), "consume\t%lu\t%lu\t%lu\t%u\t%" HB_PFS "u\n",
               receipt, expression, up09_id( up09_functions, func ),
               ( unsigned ) opcode, func->nPCodePos - 1 );
}
