#include "hbcomp.h"
#include "native.h"
#include <string.h>

#define LIMIT 128

typedef struct
{
   long origin;
   int symbol;
} VALUE;

static void count_event( const HBCI8B_EVENT * event, void * cargo )
{
   struct hbci8b * context = cargo;
   if( event->kind == 'I' )
      ++context->instructions;
   if( event->kind == 'F' )
      ++context->final;
}

static void collect_event( const HBCI8B_EVENT * event, void * cargo )
{
   struct hbci8b * context = cargo;
   if( event->kind != 'I' &&
       fprintf( context->facts, "%c\t%lu\t%ld\t%ld\t%s\n",
                event->kind, event->offset, event->a, event->b, event->name ) < 0 )
      context->failed = 1;
}

static void emit( struct hbci8b * context, char kind, HB_SIZE offset,
                  long a, long b, const char * name )
{
   HBCI8B_EVENT event;
   event.kind = kind;
   event.offset = ( unsigned long ) offset;
   event.a = a;
   event.b = b;
   hb_strncpy( event.name, name ? name : "", sizeof( event.name ) - 1 );
   count_event( &event, context );
   collect_event( &event, context );
}

void hbci8b_before( HB_COMP_DECL )
{
   if( HB_COMP_PARAM->hbci8b )
      ++HB_COMP_PARAM->hbci8b->before;
}

static void function_facts( struct hbci8b * context, PHB_HFUNC function )
{
   HB_SIZE offset;
   long definitions[ LIMIT ];
   VALUE stack[ LIMIT ];
   int sp = 0, i, active, line = 0;
   long result = -1;
   for( i = 0; i < LIMIT; ++i )
      definitions[ i ] = -i - 1;
   active = ! function->wParamCount || ( function->funFlags & HB_FUNF_USES_LOCAL_PARAMS );
   emit( context, 'F', 0, function->wParamCount, function->iFuncSuffix, function->szName );
   for( offset = 0; offset < function->nPCodePos; )
   {
      const HB_BYTE * code = function->pCode + offset;
      HB_ISIZ size = hb_compPCodeSize( function, offset );
      VALUE value = { ( long ) offset, -1 };
      int slot = 0, consumed = 0, literal = 0;
      char op = 0;
      if( size <= 0 || ( HB_SIZE ) size > function->nPCodePos - offset )
      {
         context->failed = 1;
         return;
      }
      emit( context, 'I', offset, code[ 0 ], size, NULL );
      if( code[ 0 ] == HB_P_LINE )
         line = HB_PCODE_MKUSHORT( code + 1 );
      if( active )
      {
         switch( code[ 0 ] )
         {
            case HB_P_LINE: case HB_P_FRAME: case HB_P_VFRAME: case HB_P_LARGEFRAME:
            case HB_P_LARGEVFRAME: case HB_P_MODULENAME: case HB_P_LOCALNAME:
            case HB_P_NOOP: case HB_P_SFRAME:
               break;
            case HB_P_PUSHLOCAL: case HB_P_POPLOCAL:
               slot = HB_PCODE_MKSHORT( code + 1 );
               op = code[ 0 ] == HB_P_PUSHLOCAL ? 'R' : 'W';
               break;
            case HB_P_PUSHLOCALNEAR: case HB_P_POPLOCALNEAR:
               slot = ( signed char ) code[ 1 ];
               op = code[ 0 ] == HB_P_PUSHLOCALNEAR ? 'R' : 'W';
               break;
            case HB_P_ZERO: case HB_P_ONE: case HB_P_PUSHBYTE: case HB_P_PUSHINT:
            case HB_P_PUSHLONG:
               op = 'L';
               break;
            case HB_P_PUSHNIL: case HB_P_PUSHSTR: case HB_P_PUSHSTRSHORT:
            case HB_P_PUSHSTRLARGE: case HB_P_FALSE: case HB_P_TRUE:
               op = 'V';
               break;
            case HB_P_PUSHFUNCSYM:
               op = 'S';
               value.symbol = HB_PCODE_MKUSHORT( code + 1 );
               break;
            case HB_P_PLUS: case HB_P_MINUS: case HB_P_MULT: case HB_P_DIVIDE:
               op = 'B';
               break;
            case HB_P_FUNCTION: case HB_P_DO: case HB_P_FUNCTIONSHORT: case HB_P_DOSHORT:
               consumed = size == 2 ? code[ 1 ] : HB_PCODE_MKUSHORT( code + 1 );
               op = code[ 0 ] == HB_P_DO || code[ 0 ] == HB_P_DOSHORT ? 'D' : 'C';
               break;
            case HB_P_RETVALUE: op = 'T'; break;
            case HB_P_ENDPROC: op = 'E'; break;
            case HB_P_POP: op = 'P'; break;
            default: active = 0; break;
         }
         if( ( ( op == 'R' || op == 'W' ) && ( slot <= 0 || slot >= LIMIT ) ) ||
             ( ( op == 'W' || op == 'T' || op == 'P' ) && sp < 1 ) ||
             ( op == 'B' && sp < 2 ) || sp >= LIMIT - 1 ||
             ( ( op == 'C' || op == 'D' ) &&
               ( sp < consumed + 2 || stack[ sp - consumed - 2 ].symbol < 0 ) ) )
            active = 0;
         if( ! active )
            emit( context, 'G', offset, code[ 0 ], line, NULL );
         else
         {
            switch( op )
            {
               case 'R':
                  emit( context, 'R', offset, slot, definitions[ slot ], NULL );
                  stack[ sp++ ] = value;
                  break;
               case 'W':
                  emit( context, 'W', offset, slot, stack[ --sp ].origin, NULL );
                  definitions[ slot ] = value.origin;
                  break;
               case 'L':
                  if( code[ 0 ] == HB_P_ONE ) literal = 1;
                  else if( code[ 0 ] == HB_P_PUSHBYTE ) literal = ( signed char ) code[ 1 ];
                  else if( code[ 0 ] == HB_P_PUSHINT ) literal = HB_PCODE_MKSHORT( code + 1 );
                  else if( code[ 0 ] == HB_P_PUSHLONG ) literal = HB_PCODE_MKLONG( code + 1 );
                  emit( context, 'L', offset, literal, line, NULL );
                  /* fall through */
               case 'V':
                  stack[ sp++ ] = value;
                  break;
               case 'S':
                  stack[ sp++ ] = value;
                  value.symbol = -1;
                  stack[ sp++ ] = value;
                  break;
               case 'B':
                  emit( context, 'B', offset, stack[ sp - 2 ].origin, stack[ sp - 1 ].origin, NULL );
                  sp -= 2;
                  stack[ sp++ ] = value;
                  break;
               case 'C': case 'D':
                  sp -= consumed + 2;
                  emit( context, 'C', offset, stack[ sp ].symbol, line, NULL );
                  for( i = 0; i < consumed; ++i )
                     emit( context, 'A', offset, i + 1, stack[ sp + 2 + i ].origin, NULL );
                  if( op == 'C' )
                  {
                     stack[ sp++ ] = value;
                     result = -1;
                  }
                  else
                     result = value.origin;
                  break;
               case 'T':
                  emit( context, 'T', offset, stack[ --sp ].origin, line, NULL );
                  active = 0;
                  break;
               case 'E':
                  if( result >= 0 )
                     emit( context, 'T', offset, result, line, NULL );
                  active = 0;
                  break;
               case 'P': --sp; break;
            }
         }
      }
      offset += ( HB_SIZE ) size;
   }
}

void hbci8b_export( HB_COMP_DECL )
{
   struct hbci8b * context = HB_COMP_PARAM->hbci8b;
   if( context && HB_COMP_PARAM->iLanguage == HB_LANG_C && ! HB_COMP_PARAM->iErrorCount && ! HB_COMP_PARAM->fError )
   {
      PHB_HFUNC function;
      PHB_HSYMBOL symbol;
      HB_SIZE slot = 0;
      char path[ HB_PATH_MAX ];
      PHB_FNAME name = HB_COMP_PARAM->pFileName;
      const char * extension = name->szExtension;
      HB_FNAME output = *name;
      output.szExtension = extension && strcmp( extension, ".c" ) ? extension : ".c";
      hb_fsFNameMerge( path, &output );
      if( strlen( path ) + sizeof( ".hbci8b" ) > sizeof( path ) )
         context->failed = 1;
      else
      {
         strcat( path, ".hbci8b" );
         context->facts = fopen( path, "w" );
         if( ! context->facts )
            context->failed = 1;
      }
      if( context->facts )
      {
         fprintf( context->facts, "HBCI8B\t%d\n", HBCI8B_ABI );
         for( symbol = HB_COMP_PARAM->symbols.pFirst; symbol; symbol = symbol->pNext )
            emit( context, 'S', slot++, symbol->cScope, symbol->pFunc ? symbol->pFunc->iFuncSuffix : 0, symbol->szName );
         for( function = HB_COMP_PARAM->functions.pFirst; function; function = function->pNext )
            if( function->szName && !( function->funFlags & HB_FUNF_FILE_DECL ) )
               function_facts( context, function );
         if( ! context->failed )
            fprintf( context->facts, "END\t%lu\t%lu\t%lu\n",
                     context->before, context->final, context->instructions );
         if( fclose( context->facts ) != 0 )
            context->failed = 1;
         if( context->failed )
            remove( path );
      }
      if( context->failed )
         fprintf( stderr, "HBCI8B: semantic export failed\n" );
   }
}
