#include "calls.h"

static UP09_ENTRY * up13_expressions, * up13_sequences, * up13_symbols;
static unsigned long up13_expression_id, up13_symbol_id;

static FILE * up13_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP13_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

PHB_EXPR up13_syntax( HB_COMP_DECL, PHB_EXPR expr, unsigned long sequence )
{
   PHB_HFUNC frame = HB_COMP_PARAM->functions.pLast;
   up09_remember( &up13_expressions, expr, ++up13_expression_id );
   up09_remember( &up13_sequences, expr, sequence );
   fprintf( up13_stream(), "syntax\t%lu\t%lu\t%lu\t%lu\t%d\t%d\n",
            up13_expression_id, sequence, up12_owner( frame ),
            up09_id( up12_frames, frame ),
            ( int ) expr->ExprType, expr->ExprType == HB_ET_FUNCALL );
   return expr;
}

void up13_reference( PHB_EXPR call, PHB_EXPR ref )
{
   unsigned long id = up09_id( up13_expressions, call );
   if( id )
   {
      up09_remember( &up13_expressions, ref, ++up13_expression_id );
      up09_remember( &up13_sequences, ref, up09_id( up13_sequences, call ) );
      fprintf( up13_stream(), "reference\t%lu\t%lu\n", id, up13_expression_id );
   }
}

void up13_reduced( PHB_EXPR expr )
{
   unsigned long id = up09_id( up13_expressions, expr );
   if( id && expr->ExprType != HB_ET_FUNCALL )
      fprintf( up13_stream(), "reduced\t%lu\t%d\n", id, ( int ) expr->ExprType );
}

void up13_end_expr( PHB_EXPR expr )
{
   unsigned long id = up09_forget( &up13_expressions, expr );
   up09_forget( &up13_sequences, expr );
   if( id )
      fprintf( up13_stream(), "end-expression\t%lu\n", id );
}

static unsigned long up13_symbol( PHB_HSYMBOL symbol )
{
   unsigned long id = up09_id( up13_symbols, symbol );
   if( ! id )
   {
      id = ++up13_symbol_id;
      up09_remember( &up13_symbols, symbol, id );
      fprintf( up13_stream(), "symbol\t%lu\t%d\t%s\n", id, symbol->iFunc, symbol->szName );
   }
   return id;
}

static void up13_association( PHB_HSYMBOL symbol, unsigned long attempt, const char * site )
{
   unsigned long id = up13_symbol( symbol );
   fprintf( up13_stream(), "association\t%lu\t%lu\t%u\t%s\n",
            id, attempt, ( unsigned ) symbol->cScope, site );
}

static void up13_select( HB_COMP_DECL, PHB_EXPR expr, PHB_HSYMBOL symbol,
                          HB_USHORT slot, int flags, const char * path )
{
   unsigned long id = up09_id( up13_expressions, expr );
   if( id )
   {
      PHB_HFUNC frame = HB_COMP_PARAM->functions.pLast;
      unsigned long sym = up13_symbol( symbol );
      fprintf( up13_stream(), "select\t%lu\t%lu\t%u\t%d\t%u\t%lu\t%d\t%lu\t%lu\t%lu\t%s\n",
               id, sym, ( unsigned ) slot, flags, ( unsigned ) symbol->cScope,
               up09_id( up09_functions, symbol->pFunc ), symbol->pFunc != NULL,
               up12_owner( frame ), up09_id( up12_frames, frame ),
               up09_id( up13_sequences, expr ), path );
   }
}

HB_BYTE up13_operation( HB_COMP_DECL, PHB_EXPR expr, const char * operation, HB_BYTE opcode )
{
   unsigned long id = up09_id( up13_expressions, expr );
   if( id )
      fprintf( up13_stream(), "operation\t%lu\t%lu\t%s\t%u\n", id,
               up09_id( up12_frames, HB_COMP_PARAM->functions.pLast ), operation, ( unsigned ) opcode );
   return opcode;
}

static void up13_final( HB_COMP_DECL )
{
   PHB_HSYMBOL symbol;
   for( symbol = HB_COMP_PARAM->symbols.pFirst; symbol; symbol = symbol->pNext )
   {
      unsigned long id = up09_forget( &up13_symbols, symbol );
      if( id )
         fprintf( up13_stream(), "final\t%lu\t%lu\t%d\t%u\n", id,
                  up09_id( up09_functions, symbol->pFunc ), symbol->pFunc != NULL,
                  ( unsigned ) symbol->cScope );
   }
}
