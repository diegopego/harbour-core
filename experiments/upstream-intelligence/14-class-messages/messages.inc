#include "messages.h"

static UP09_ENTRY * up14_expressions, * up14_symbols;
static unsigned long up14_expression_id, up14_symbol_id;

static FILE * up14_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP14_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

static unsigned long up14_id( PHB_EXPR expr )
{
   unsigned long id = up09_id( up14_expressions, expr );
   if( expr && ! id )
   {
      id = ++up14_expression_id;
      up09_remember( &up14_expressions, expr, id );
      fprintf( up14_stream(), "expression\t%lu\t%d\n", id, ( int ) expr->ExprType );
   }
   return id;
}

void up14_forget( PHB_EXPR expr )
{
   unsigned long id = up09_forget( &up14_expressions, expr );
   if( id )
      fprintf( up14_stream(), "free\t%lu\n", id );
}

void up14_copy( PHB_EXPR target, PHB_EXPR source )
{
   unsigned long id = up09_id( up14_expressions, source );
   up14_forget( target );
   if( id )
   {
      unsigned long copy = up14_id( target );
      fprintf( up14_stream(), "copy\t%lu\t%lu\n", id, copy );
   }
}

PHB_EXPR up14_site( PHB_EXPR expr, unsigned long first, unsigned long last )
{
   unsigned long id = up14_id( expr );
   fprintf( up14_stream(), "site\t%lu\t%lu\t%lu\n", id, first, last );
   return expr;
}

PHB_EXPR up14_send( HB_COMP_DECL, PHB_EXPR expr, unsigned long sequence, const char * source )
{
   unsigned long id = up14_id( expr );
   fprintf( up14_stream(), "send\t%lu\t%lu\t%s\t%lu\t%lu\t%s\n",
            id, sequence, source, up12_owner( HB_COMP_PARAM->functions.pLast ),
            up09_id( up13_expressions, expr ),
            expr->value.asMessage.szMessage ? expr->value.asMessage.szMessage : "-" );
   return expr;
}

PHB_EXPR up14_receiver( PHB_EXPR expr, unsigned long first, unsigned long last )
{
   unsigned long id = up14_id( expr );
   unsigned long receiver = up14_id( expr->value.asMessage.pObject );
   if( receiver )
      fprintf( up14_stream(), "receiver\t%lu\t%lu\t%lu\t%lu\n", id, receiver, first, last );
   return expr;
}

void up14_assignment( HB_COMP_DECL, PHB_EXPR expr )
{
   PHB_EXPR left = expr->value.asOperator.pLeft, right = expr->value.asOperator.pRight;
   unsigned long binding = up09_id( up09_expressions, left );
   unsigned long value = up09_id( up14_expressions, right );
   if( binding && value )
      fprintf( up14_stream(), "assignment\t%lu\t%lu\t%lu\n", binding, value,
               up12_owner( HB_COMP_PARAM->functions.pLast ) );
}

static unsigned long up14_symbol( PHB_HSYMBOL symbol )
{
   unsigned long id = up09_id( up14_symbols, symbol );
   if( ! id )
   {
      id = ++up14_symbol_id;
      up09_remember( &up14_symbols, symbol, id );
      fprintf( up14_stream(), "symbol\t%lu\t%d\t%s\n", id, symbol->iFunc, symbol->szName );
   }
   return id;
}

static void up14_selection( HB_COMP_DECL, PHB_EXPR expr, PHB_HSYMBOL symbol,
                            HB_BOOL setter, const char * opcode )
{
   if( expr )
   {
      PHB_EXPR object = expr->value.asMessage.pObject;
      unsigned long id = up14_id( expr ), receiver = up14_id( object );
      unsigned long selected = symbol ? up14_symbol( symbol ) : 0;
      fprintf( up14_stream(), "selection\t%lu\t%lu\t%lu\t%lu\t%lu\t%d\t%s\t%lu\n",
               id, receiver, up09_id( up09_expressions, object ),
               up09_id( up13_expressions, object ), selected, setter, opcode,
               up09_id( up12_frames, HB_COMP_PARAM->functions.pLast ) );
   }
}

static void up14_argument( unsigned long operation, unsigned index, unsigned element, PHB_EXPR arg )
{
   unsigned long id = up14_id( arg );
   fprintf( up14_stream(), "argument\t%lu\t%u\t%u\t%lu\t%lu\t%d\t",
            operation, index, element, id, up09_id( up13_expressions, arg ), ( int ) arg->ExprType );
   if( arg->ExprType == HB_ET_STRING )
   {
      HB_SIZE i;
      for( i = 0; i < arg->nLength; ++i )
         fprintf( up14_stream(), "%02x", ( unsigned char ) arg->value.asString.string[ i ] );
   }
   fputc( '\n', up14_stream() );
}

HB_BYTE up14_operation( HB_COMP_DECL, PHB_EXPR expr, const char * role,
                        const char * name, HB_BYTE opcode, int count )
{
   unsigned long id = up14_id( expr );
   PHB_EXPR list = expr->value.asMessage.pParms;
   unsigned long frame = up09_id( up12_frames, HB_COMP_PARAM->functions.pLast );
   static unsigned long operation_id;
   unsigned long operation = ++operation_id;
   fprintf( up14_stream(), "operation\t%lu\t%lu\t%lu\t%s\t%s\t%u\t%d\n",
            operation, id, frame, role, name, ( unsigned ) opcode, count );
   if( list && ( strcmp( role, "atribuicao" ) == 0 ||
                 ( strcmp( role, "invocacao" ) == 0 &&
                   ( list->ExprType == HB_ET_ARGLIST || list->ExprType == HB_ET_MACROARGLIST ) ) ) )
   {
      PHB_EXPR arg;
      unsigned index = 0;
      HB_BOOL setter = strcmp( role, "atribuicao" ) == 0;
      for( arg = setter ? list : list->value.asList.pExprList; arg; arg = setter ? NULL : arg->pNext )
      {
         up14_argument( operation, ++index, 0, arg );
         if( arg->ExprType == HB_ET_ARRAY )
         {
            PHB_EXPR item;
            unsigned element = 0;
            for( item = arg->value.asList.pExprList; item; item = item->pNext )
            {
               ++element;
               if( item->ExprType == HB_ET_STRING )
                  up14_argument( operation, index, element, item );
            }
         }
      }
   }
   return opcode;
}

static void up14_end_symbols( void )
{
   while( up14_symbols )
      up09_forget( &up14_symbols, up14_symbols->object );
}

PHB_EXPR up14_call_result( HB_COMP_DECL, PHB_EXPR expr )
{
   if( expr->ExprType == HB_ET_SEND )
   {
      unsigned long id = up14_id( expr );
      fprintf( up14_stream(), "call-result\t%lu\t%lu\n",
               id, up09_id( up13_expressions, expr ) );
      HB_SYMBOL_UNUSED( HB_COMP_PARAM );
   }
   return expr;
}

void up14_eval( HB_COMP_DECL, PHB_EXPR expr )
{
   up14_send( HB_COMP_PARAM, expr, 0, "eval" );
}
