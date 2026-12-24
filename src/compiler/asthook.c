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

/* Use the same zero-based slot as the generated pcode. The final scope
 * is only available after forward declarations have been resolved. */
void hb_compAstRoutineUse( HB_COMP_DECL, HB_USHORT slot )
{
   PHB_EXPR expr = HB_COMP_PARAM->pLex->activeExpr;
   if( expr && ( expr->ExprType == HB_ET_FUNNAME || expr->ExprType == HB_ET_FUNREF ) )
      fprintf( hb_compAstStream, "{\"event\":\"routineUse\",\"slot\":%u,\"node\":%lu,"
               "\"origin\":%lu,\"kind\":\"%s\"}\n", ( unsigned ) slot,
               ( unsigned long ) expr->astNode, ( unsigned long ) expr->origin,
               expr->ExprType == HB_ET_FUNREF ? "address" : "call" );
}

void hb_compAstRoutines( HB_COMP_DECL )
{
   PHB_HSYMBOL sym;
   unsigned slot = 0;
   for( sym = HB_COMP_PARAM->symbols.pFirst; sym; sym = sym->pNext, ++slot )
   {
      if( sym->iFunc )
      {
         HB_SYMBOLSCOPE scope = sym->cScope;
         const char * kind = scope & HB_FS_INITEXIT ? "special" :
                             scope & HB_FS_LOCAL ? ( scope & HB_FS_STATIC ? "static" :
                                                     scope & HB_FS_PUBLIC ? "public" : "local" ) :
                             scope & HB_FS_DEFERRED ? "deferred" : "external";
         fprintf( hb_compAstStream, "{\"event\":\"routine\",\"slot\":%u,\"origin\":%lu,"
                  "\"kind\":\"%s\",\"name\":", slot, ( unsigned long ) sym->astOrigin, kind );
         hb_astString( sym->szName );
         fputs( "}\n", hb_compAstStream );
      }
   }
}

/* These IDs are local to a compiler stream, never pointer values.
 * A single PP origin may be expanded into several distinct declarations. */
PHB_EXPR hb_compAstBlockParam( PHB_EXPR block, HB_SIZE origin )
{
   PHB_CBVAR var = block->value.asCodeblock.pLocals;
   while( var->pNext )
      var = var->pNext;
   var->astOrigin = origin;
   return block;
}

void hb_compAstDeclaration( HB_COMP_DECL, PHB_HVAR var, HB_USHORT slot )
{
   PHB_HFUNC owner = HB_COMP_PARAM->functions.pLast;
   HB_BOOL block = ! owner->szName;
   HB_BOOL param = HB_COMP_PARAM->iVarScope == HB_VSCOMP_PARAMETER;
   const char * kind;
   if( HB_COMP_PARAM->iVarScope == HB_VSCOMP_TH_STATIC )
      kind = "threadStatic";
   else if( HB_COMP_PARAM->iVarScope == HB_VSCOMP_STATIC )
      kind = "static";
   else if( block )
      kind = param ? "blockParameter" : "blockLocal";
   else
      kind = param ? "parameter" : "local";
   while( owner && ! owner->szName )
      owner = owner->pOwner;
   var->astSymbol = ++HB_COMP_PARAM->pLex->astSymbols;
   fprintf( hb_compAstStream, "{\"event\":\"declaration\",\"symbol\":%lu,\"origin\":%lu,"
            "\"slot\":%u,\"kind\":\"%s\",\"owner\":",
            ( unsigned long ) var->astSymbol, ( unsigned long ) HB_COMP_PARAM->pLex->activeOrigin,
            ( unsigned ) slot, kind );
   hb_astString( owner ? owner->szName : "" );
   fputs( ",\"name\":", hb_compAstStream );
   hb_astString( var->szName );
   fputs( "}\n", hb_compAstStream );
}

void hb_compAstBinding( HB_SIZE symbol, HB_SIZE node, HB_SIZE origin, int scope,
                        int slot, const char * name, HB_BOOL folded )
{
   fprintf( hb_compAstStream, "{\"event\":\"binding\",\"symbol\":%lu,\"node\":%lu,"
            "\"origin\":%lu,\"scope\":%d,\"slot\":%d,\"captured\":%s,\"folded\":%s,\"name\":",
            ( unsigned long ) symbol, ( unsigned long ) node, ( unsigned long ) origin,
            scope, slot, scope == HB_VS_CBLOCAL_VAR ? "true" : "false", folded ? "true" : "false" );
   hb_astString( name );
   fputs( "}\n", hb_compAstStream );
}

/* Discarded expressions have lexical identity but no emitted VM slot. */
void hb_compAstDiscardedBinding( PHB_EXPR expr, HB_SIZE symbol, int scope )
{
   fprintf( hb_compAstStream, "{\"event\":\"discardedBinding\",\"symbol\":%lu,\"node\":%lu,"
            "\"origin\":%lu,\"scope\":%d,\"captured\":%s,\"name\":",
            ( unsigned long ) symbol, ( unsigned long ) expr->astNode,
            ( unsigned long ) expr->origin, scope,
            ( scope & HB_VS_CBLOCAL_VAR ) ? "true" : "false" );
   hb_astString( expr->value.asSymbol.name );
   fputs( "}\n", hb_compAstStream );
}

/* Mirror the Bison stack. Replace the RHS with its parent only after
 * emitting all child ids. Rule zero denotes a terminal. */
void hb_compAstSyntax( HB_COMP_DECL, HB_SIZE * base, int count, const char * name, int rule, HB_SIZE origin )
{
   int i;
   HB_SIZE id = ++HB_COMP_PARAM->pLex->syntaxNodes;
   fprintf( hb_compAstStream, "{\"event\":\"syntax\",\"id\":%lu,\"rule\":%d,\"origin\":%lu,\"name\":",
            ( unsigned long ) id, rule, ( unsigned long ) origin );
   hb_astString( name );
   fputs( ",\"children\":[", hb_compAstStream );
   for( i = 0; i < count; ++i )
      fprintf( hb_compAstStream, "%s%lu", i ? "," : "", ( unsigned long ) base[ i ] );
   fputs( "]}\n", hb_compAstStream );
   base[ 0 ] = id;
}

void hb_compAstInput( const char * file )
{
   fputs( "{\"event\":\"input\",\"file\":", hb_compAstStream );
   hb_astString( file );
   fputs( "}\n", hb_compAstStream );
}

void hb_compAstSource( HB_SIZE id, const char * file, int line, HB_SIZE col, HB_SIZE len )
{
   fprintf( hb_compAstStream, "{\"event\":\"source\",\"id\":%lu,\"file\":", ( unsigned long ) id );
   hb_astString( file );
   fprintf( hb_compAstStream, ",\"line\":%d,\"column\":%lu,\"length\":%lu}\n",
            line, ( unsigned long ) col, ( unsigned long ) len );
}

const char * hb_pp_astSpelling( void * cargo, const char * name )
{
   return hb_compIdentifierNew( ( PHB_COMP ) cargo, name, HB_IDENT_COPY );
}

/* NEXT accepts an optional spelling, not a new VM lookup. Only attach
 * it to a matching loop variable from this production, never an outer FOR. */
void hb_compAstEndFor( HB_COMP_DECL, PHB_EXPR control )
{
   const char * name = HB_COMP_PARAM->pLex->nextName;
   if( name )
   {
      HB_SIZE origin = HB_COMP_PARAM->pLex->nextOrigin, node = 0;
      HB_BOOL list = control && control->ExprType == HB_ET_ARGLIST;
      PHB_EXPR item = list ? control->value.asList.pExprList : control;
      HB_COMP_PARAM->pLex->nextName = NULL;
      for( ; item; item = list ? item->pNext : NULL )
      {
         if( ( item->ExprType == HB_ET_VARIABLE || item->ExprType == HB_ET_VARREF ) &&
             hb_stricmp( name, item->value.asSymbol.name ) == 0 )
         {
            node = item->astNode;
            break;
         }
      }
      fprintf( hb_compAstStream, "{\"event\":\"role\",\"kind\":\"next\",\"origin\":%lu,\"control\":%lu}\n",
               ( unsigned long ) origin, ( unsigned long ) node );
   }
}

void hb_pp_astClock( const char * name )
{
   fprintf( hb_compAstStream, "{\"event\":\"clock\",\"name\":\"%s\"}\n", name );
}

void hb_pp_astText( HB_SIZE origin )
{
   fprintf( hb_compAstStream, "{\"event\":\"role\",\"kind\":\"text\",\"origin\":%lu}\n",
            ( unsigned long ) origin );
}

PHB_EXPR hb_compAstSelector( PHB_EXPR expr, HB_SIZE origin )
{
   expr->origin = origin;
   if( origin )
      fprintf( hb_compAstStream, "{\"event\":\"role\",\"kind\":\"selector\",\"origin\":%lu}\n",
               ( unsigned long ) origin );
   return expr;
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

/* Walk discarded value operands. Alias targets, macro names, routine
 * symbols and complete nested blocks need their own resolution context. */
void hb_compAstDiscardedExpr( HB_COMP_DECL, PHB_EXPR expr )
{
   if( ! expr )
      return;
   if( hb_astBinary( expr ) )
   {
      hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asOperator.pLeft );
      hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asOperator.pRight );
   }
   else
   {
      PHB_EXPR item;
      switch( expr->ExprType )
      {
         case HB_ET_VARIABLE:
         case HB_ET_VARREF:
            hb_compAstDiscardedVariable( HB_COMP_PARAM, expr );
            break;
         case HB_EO_POSTINC:
         case HB_EO_POSTDEC:
         case HB_EO_PREINC:
         case HB_EO_PREDEC:
         case HB_EO_NEGATE:
         case HB_EO_NOT:
            hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asOperator.pLeft );
            break;
         case HB_ET_REFERENCE:
            hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asReference );
            break;
         case HB_ET_ARRAYAT:
            hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asList.pExprList );
            hb_compAstDiscardedExpr( HB_COMP_PARAM, expr->value.asList.pIndex );
            break;
         case HB_ET_ARRAY:
         case HB_ET_HASH:
         case HB_ET_IIF:
         case HB_ET_LIST:
         case HB_ET_ARGLIST:
            for( item = expr->value.asList.pExprList; item; item = item->pNext )
               hb_compAstDiscardedExpr( HB_COMP_PARAM, item );
            break;
         default:
            break;
      }
   }
}

static void hb_astExpr( PHB_EXPR expr, unsigned depth )
{
   const char * op;
   if( ! expr || depth >= 160 )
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
      fprintf( hb_compAstStream, "{\"kind\":\"variable\",\"node\":%lu,\"origin\":%lu,\"name\":",
               ( unsigned long ) expr->astNode, ( unsigned long ) expr->origin );
      hb_astString( expr->value.asSymbol.name );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_NUMERIC && expr->value.asNum.NumType == HB_ET_LONG )
      fprintf( hb_compAstStream, "{\"kind\":\"integer\",\"value\":%lld}", ( long long ) expr->value.asNum.val.l );
   else if( expr->ExprType == HB_ET_NONE )
      fputs( "{\"kind\":\"empty\"}", hb_compAstStream );
   else if( expr->ExprType == HB_ET_NUMERIC )
      fprintf( hb_compAstStream, "{\"kind\":\"double\",\"value\":\"%.17g\",\"decimals\":%u}",
               expr->value.asNum.val.d, ( unsigned ) expr->value.asNum.bDec );
   else if( expr->ExprType == HB_ET_DATE || expr->ExprType == HB_ET_TIMESTAMP )
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",\"julian\":%ld,\"milliseconds\":%ld}",
               expr->ExprType == HB_ET_DATE ? "date" : "timestamp", expr->value.asDate.lDate,
               expr->ExprType == HB_ET_DATE ? 0L : expr->value.asDate.lTime );
   else if( expr->ExprType == HB_EO_POSTINC || expr->ExprType == HB_EO_POSTDEC ||
            expr->ExprType == HB_EO_PREINC || expr->ExprType == HB_EO_PREDEC ||
            expr->ExprType == HB_EO_NOT || expr->ExprType == HB_EO_NEGATE )
   {
      const char * name = expr->ExprType == HB_EO_POSTINC ? "POSTINC" :
                          expr->ExprType == HB_EO_POSTDEC ? "POSTDEC" :
                          expr->ExprType == HB_EO_PREINC ? "PREINC" :
                          expr->ExprType == HB_EO_PREDEC ? "PREDEC" :
                          expr->ExprType == HB_EO_NOT ? "NOT" : "NEGATE";
      fprintf( hb_compAstStream, "{\"kind\":\"unary\",\"op\":\"%s\",\"operand\":", name );
      hb_astExpr( expr->value.asOperator.pLeft, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_ALIAS || expr->ExprType == HB_ET_FUNREF ||
            expr->ExprType == HB_ET_VARREF )
   {
      const char * kind = expr->ExprType == HB_ET_ALIAS ? "alias" :
                          expr->ExprType == HB_ET_FUNREF ? "functionRef" : "variableRef";
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",\"node\":%lu,\"origin\":%lu,\"name\":",
               kind, ( unsigned long ) expr->astNode, ( unsigned long ) expr->origin );
      hb_astString( expr->value.asSymbol.name );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_REFERENCE )
   {
      fputs( "{\"kind\":\"reference\",\"target\":", hb_compAstStream );
      hb_astExpr( expr->value.asReference, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_ALIASVAR || expr->ExprType == HB_ET_ALIASEXPR )
   {
      HB_BOOL var = expr->ExprType == HB_ET_ALIASVAR;
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",\"alias\":", var ? "aliasVar" : "aliasExpr" );
      hb_astExpr( expr->value.asAlias.pAlias, depth + 1 );
      fputs( ",\"target\":", hb_compAstStream );
      hb_astExpr( var ? expr->value.asAlias.pVar : expr->value.asAlias.pExpList, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_MACRO || expr->ExprType == HB_ET_RTVAR )
   {
      HB_BOOL macro = expr->ExprType == HB_ET_MACRO;
      const char * name = macro ? expr->value.asMacro.szMacro : expr->value.asRTVar.szName;
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",\"origin\":%lu,\"value\":",
               macro ? "macro" : "runtimeVariable", ( unsigned long ) expr->origin );
      if( name )
         hb_astString( name );
      else
         hb_astExpr( macro ? expr->value.asMacro.pExprList : expr->value.asRTVar.pMacro, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
   else if( expr->ExprType == HB_ET_SETGET )
   {
      fputs( "{\"kind\":\"setGet\",\"variable\":", hb_compAstStream );
      hb_astExpr( expr->value.asSetGet.pVar, depth + 1 );
      fputs( ",\"target\":", hb_compAstStream );
      hb_astExpr( expr->value.asSetGet.pExpr, depth + 1 );
      fputc( '}', hb_compAstStream );
   }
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
      fprintf( hb_compAstStream, "{\"kind\":\"function\",\"node\":%lu,\"origin\":%lu,\"name\":", ( unsigned long ) expr->astNode, ( unsigned long ) expr->origin );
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
   else if( expr->ExprType == HB_ET_IIF || expr->ExprType == HB_ET_MACROARGLIST ||
            expr->ExprType == HB_ET_CODEBLOCK || expr->ExprType == HB_ET_LIST || expr->ExprType == HB_ET_ARGLIST ||
            expr->ExprType == HB_ET_ARRAY || expr->ExprType == HB_ET_HASH )
   {
      HB_BOOL block = expr->ExprType == HB_ET_CODEBLOCK;
      PHB_EXPR item = block ? expr->value.asCodeblock.pExprList : expr->value.asList.pExprList;
      const char * kind = block ? "block" : expr->ExprType == HB_ET_IIF ? "iif" :
                          expr->ExprType == HB_ET_MACROARGLIST ? "macroArguments" :
                          expr->ExprType == HB_ET_LIST ? "list" :
                          expr->ExprType == HB_ET_ARGLIST ? "arguments" :
                          expr->ExprType == HB_ET_ARRAY ? "array" : "hash";
      fprintf( hb_compAstStream, "{\"kind\":\"%s\",", kind );
      if( block )
      {
         PHB_CBVAR param;
         fprintf( hb_compAstStream, "\"flags\":%u,\"parameters\":[", ( unsigned ) expr->value.asCodeblock.flags );
         for( param = expr->value.asCodeblock.pLocals; param; param = param->pNext )
         {
            hb_astString( param->szName );
            if( param->pNext )
               fputc( ',', hb_compAstStream );
         }
         fputs( "],", hb_compAstStream );
      }
      fputs( "\"items\":[", hb_compAstStream );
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
      fprintf( hb_compAstStream, "{\"event\":\"expression\",\"context\":\"%s\",\"tree\":", context );
      hb_astExpr( expr, 0 );
      fputs( "}\n", hb_compAstStream );
   }
}
#endif
