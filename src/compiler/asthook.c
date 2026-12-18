/* Experimental read-only AST stream for the single-process test driver. */
#ifdef HB_AST_HOOK_TEST
#include "hbcomp.h"

FILE * hb_compAstStream;

static void hb_astString( const char * text )
{
   const unsigned char * p = ( const unsigned char * ) text;
   fputc( '"', hb_compAstStream );
   while( *p )
   {
      if( *p < 32 || *p == '"' || *p == '\\' )
         fprintf( hb_compAstStream, "\\u%04x", ( unsigned ) *p );
      else
         fputc( *p, hb_compAstStream );
      ++p;
   }
   fputc( '"', hb_compAstStream );
}

void hb_compAstSource( HB_SIZE id, const char * file, int line, HB_SIZE col, HB_SIZE len )
{
   fprintf( hb_compAstStream, "{\"event\":\"source\",\"id\":%lu,\"file\":", ( unsigned long ) id );
   hb_astString( file );
   fprintf( hb_compAstStream, ",\"line\":%d,\"column\":%lu,\"length\":%lu}\n",
            line, ( unsigned long ) col, ( unsigned long ) len );
}

void hb_pp_astExpansion( HB_SIZE id, const char * type, HB_SIZE rule, HB_SIZE use, HB_SIZE parent, HB_SIZE outer )
{
   fprintf( hb_compAstStream, "{\"event\":\"expand\",\"id\":%lu,\"type\":", ( unsigned long ) id );
   hb_astString( type );
   fprintf( hb_compAstStream, ",\"rule\":%lu,\"use\":%lu,\"parent\":%lu,\"caller\":%lu}\n",
            ( unsigned long ) rule, ( unsigned long ) use, ( unsigned long ) parent, ( unsigned long ) outer );
}

/* Attach provenance before hb_compExprSetOperand can rotate the tree. */
PHB_EXPR hb_compAstOperator( PHB_EXPR expr, HB_SIZE origin, HB_SIZE expansion )
{
   expr->opOrigin = origin;
   expr->expansion = expansion;
   return expr;
}

static const char * hb_astBinary( PHB_EXPR expr )
{
   switch( expr->ExprType )
   {
#define HB_AST_CASE( op ) case HB_EO_##op: return #op
      HB_AST_CASE( ASSIGN );
      HB_AST_CASE( PLUSEQ );
      HB_AST_CASE( MINUSEQ );
      HB_AST_CASE( MULTEQ );
      HB_AST_CASE( DIVEQ );
      HB_AST_CASE( MODEQ );
      HB_AST_CASE( EXPEQ );
      HB_AST_CASE( OR );
      HB_AST_CASE( AND );
      HB_AST_CASE( EQUAL );
      HB_AST_CASE( EQ );
      HB_AST_CASE( NE );
      HB_AST_CASE( IN );
      HB_AST_CASE( LT );
      HB_AST_CASE( GT );
      HB_AST_CASE( LE );
      HB_AST_CASE( GE );
      HB_AST_CASE( PLUS );
      HB_AST_CASE( MINUS );
      HB_AST_CASE( MULT );
      HB_AST_CASE( DIV );
      HB_AST_CASE( MOD );
      HB_AST_CASE( POWER );
#undef HB_AST_CASE
      default: return NULL;
   }
}

static void hb_astExpr( PHB_EXPR expr, unsigned depth )
{
   const char * op;
   if( ! expr || depth >= 48 )
   {
      fputs( "{\"kind\":\"opaque\"}", hb_compAstStream );
      return;
   }
   op = hb_astBinary( expr );
   if( op )
   {
      fprintf( hb_compAstStream, "{\"kind\":\"binary\",\"op\":\"%s\",\"origin\":%lu,\"expansion\":%lu,\"left\":",
               op, ( unsigned long ) expr->opOrigin, ( unsigned long ) expr->expansion );
      hb_astExpr( expr->value.asOperator.pLeft, depth + 1 );
      fputs( ",\"right\":", hb_compAstStream );
      hb_astExpr( expr->value.asOperator.pRight, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_VARIABLE )
   {
      fprintf( hb_compAstStream, "{\"kind\":\"variable\",\"origin\":%lu,\"name\":", ( unsigned long ) expr->origin );
      hb_astString( expr->value.asSymbol.name );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_NUMERIC && expr->value.asNum.NumType == HB_ET_LONG )
      fprintf( hb_compAstStream, "{\"kind\":\"integer\",\"value\":%lld}", ( long long ) expr->value.asNum.val.l );
   else if( expr->ExprType == HB_ET_NIL )
      fputs( "{\"kind\":\"nil\"}", hb_compAstStream );
   else if( expr->ExprType == HB_ET_LOGICAL )
      fprintf( hb_compAstStream, "{\"kind\":\"logical\",\"value\":%s}", expr->value.asLogical ? "true" : "false" );
   else if( expr->ExprType == HB_ET_STRING )
   {
      HB_SIZE i;
      fputs( "{\"kind\":\"string\",\"bytesHex\":\"", hb_compAstStream );
      for( i = 0; i < expr->nLength; ++i )
         fprintf( hb_compAstStream, "%02x", ( unsigned char ) expr->value.asString.string[ i ] );
      fputs( "\"}", hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_ARRAYAT )
   {
      fputs( "{\"kind\":\"index\",\"base\":", hb_compAstStream );
      hb_astExpr( expr->value.asList.pExprList, depth + 1 );
      fputs( ",\"index\":", hb_compAstStream );
      hb_astExpr( expr->value.asList.pIndex, depth + 1 );
      fprintf( hb_compAstStream, ",\"reference\":%s}", expr->value.asList.reference ? "true" : "false" );
   }
   else if( expr->ExprType == HB_ET_SELF )
      fputs( "{\"kind\":\"self\"}", hb_compAstStream );
   else if( expr->ExprType == HB_ET_SEND )
   {
      fputs( "{\"kind\":\"send\",\"receiver\":", hb_compAstStream );
      if( expr->value.asMessage.pObject )
         hb_astExpr( expr->value.asMessage.pObject, depth + 1 );
      else
         fputs( "{\"kind\":\"implicit\"}", hb_compAstStream );
      fputs( ",\"selector\":", hb_compAstStream );
      if( expr->value.asMessage.szMessage )
      {
         fprintf( hb_compAstStream, "{\"kind\":\"selector\",\"origin\":%lu,\"name\":", ( unsigned long ) expr->origin );
         hb_astString( expr->value.asMessage.szMessage );
         fputc( '}', hb_compAstStream );
      }
      else
         hb_astExpr( expr->value.asMessage.pMessage, depth + 1 );
      fputs( ",\"arguments\":", hb_compAstStream );
      if( expr->value.asMessage.pParms )
         hb_astExpr( expr->value.asMessage.pParms, depth + 1 );
      else
         fputs( "null", hb_compAstStream );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_FUNNAME )
   {
      fprintf( hb_compAstStream, "{\"kind\":\"function\",\"origin\":%lu,\"name\":", ( unsigned long ) expr->origin );
      hb_astString( expr->value.asSymbol.name );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_FUNCALL )
   {
      fputs( "{\"kind\":\"call\",\"callee\":", hb_compAstStream );
      hb_astExpr( expr->value.asFunCall.pFunName, depth + 1 );
      fputs( ",\"arguments\":", hb_compAstStream );
      if( expr->value.asFunCall.pParms )
         hb_astExpr( expr->value.asFunCall.pParms, depth + 1 );
      else
         fputs( "{\"kind\":\"arguments\",\"items\":[]}", hb_compAstStream );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_LIST || expr->ExprType == HB_ET_ARGLIST ||
            expr->ExprType == HB_ET_ARRAY || expr->ExprType == HB_ET_HASH )
   {
      PHB_EXPR item = expr->value.asList.pExprList;
      const char * kind = expr->ExprType == HB_ET_LIST ? "list" :
                          expr->ExprType == HB_ET_ARGLIST ? "arguments" :
                          expr->ExprType == HB_ET_ARRAY ? "array" : "hash";
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",\"items\":[", kind );
      for( ; item; item = item->pNext )
      {
         hb_astExpr( item, depth + 1 );
         if( item->pNext )
            fputc( ',', hb_compAstStream );
      }
      fputs( "]}", hb_compAstStream );
   }
   else
   {
      fputs( "{\"kind\":\"opaque\",\"description\":", hb_compAstStream );
      hb_astString( hb_compExprDescription( expr ) );
      fputc( '}', hb_compAstStream );
   }
}

void hb_compAstRoot( PHB_EXPR expr, const char * context )
{
   HB_BOOL list = expr && expr->ExprType == HB_ET_LIST;
   if( list )
      expr = expr->value.asList.pExprList;
   for( ; expr; expr = list ? expr->pNext : NULL )
   {
      if( hb_astBinary( expr ) )
      {
         fprintf( hb_compAstStream, "{\"event\":\"expression\",\"context\":\"%s\",\"tree\":", context );
         hb_astExpr( expr, 0 );
         fputs( "}\n", hb_compAstStream );
      }
   }
}
#endif
