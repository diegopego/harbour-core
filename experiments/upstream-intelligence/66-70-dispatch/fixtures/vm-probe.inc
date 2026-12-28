/* Single threaded, reviewed fixtures only. All tracked objects remain live. */
#ifdef HB_MT_VM
#error concurrent tracing unsupported
#endif
HB_FUNC_EXTERN( EXTERNALRESULT );
static unsigned sequence;
static void * ids[ 16 ];
static unsigned identityOf( PHB_ITEM value )
{
   void * id = HB_IS_BLOCK( value ) ? hb_codeblockId( value ) : hb_arrayId( value );
   unsigned i;
   if( ! id ) abort();
   for( i = 0; i < 16; ++i )
      if( ! ids[ i ] || ids[ i ] == id )
      {
         ids[ i ] = id;
         return i + 1;
      }
   abort();
}

static void prefix( void )
{
   if( hb_vmIsMt() ) abort();
   fprintf( stderr, "%s %s %u ", getenv( "SESSION" ), getenv( "PRODUCT" ), ++sequence );
}

HB_FUNC( IDENTITY )
{
   hb_retni( identityOf( hb_param( 1, HB_IT_ANY ) ) );
}

HB_FUNC( RECORDEVENT )
{
   prefix();
   fprintf( stderr, "%s\n", hb_parc( 1 ) );
}

static unsigned providerOf( const HB_STACK_STATE * state );

static void hbciSelected( PHB_SYMB msg, PHB_SYMB selected, const HB_STACK_STATE * state )
{
   if( state->uiClass && strcmp( msg->szName, "RESULT" ) == 0 )
   {
      PHB_ITEM obj = hb_stackSelfItem();
      unsigned provider = providerOf( state );
      if( strcmp( selected->szName, "EXTERNALRESULT" ) == 0 &&
          selected->value.pFunPtr != HB_FUNCNAME( EXTERNALRESULT ) ) abort();
      prefix();
      fprintf( stderr, "[\"select\",%u,\"%s\",\"%s\",%u,%u,\"%s\",%u,\"%s\",\"%s\",%u]\n",
               identityOf( obj ), hb_objGetClsName( obj ), msg->szName, state->uiClass,
               state->uiMethod, hb_clsName( provider ), provider, selected->szName,
               hb_clsName( state->uiClass ), ( unsigned ) hb_stackItem( hb_stackBaseProcOffset( 1 ) )->item.asSymbol.stackstate->uiLineNo );
   }
}

static void hbciPCode( PHB_SYMB symbol, HB_USHORT slot, HB_SIZE offset )
{
   HB_SYMBOL_UNUSED( symbol );
   HB_SYMBOL_UNUSED( slot );
   HB_SYMBOL_UNUSED( offset );
}

static void sendSite( int args, HB_SIZE offset )
{
   PHB_ITEM symbol = hb_stackItemFromTop( -2 - args );
   if( HB_IS_SYMBOL( symbol ) && strcmp( symbol->item.asSymbol.value->szName, "RESULT" ) == 0 )
   {
      prefix();
      fprintf( stderr, "[\"site\",\"%s\",%" HB_PFS "u]\n",
               hb_stackBaseItem()->item.asSymbol.value->szName, offset );
   }
}

static void evalSite( PHB_ITEM block )
{
   unsigned i;
   for( i = 0; i < 16 && ids[ i ]; ++i )
      if( ids[ i ] == hb_codeblockId( block ) )
      {
         prefix();
         fprintf( stderr, "[\"eval\",%u,%u]\n", i + 1, block->item.asBlock.value->uiLocals );
      }
}
