/* This hook is installed only in the private VM built for observe-runtime. */
static unsigned s_hbci_send;

HB_FUNC( HBCI_FIXTURE_SEND_MARK )
{
   s_hbci_send = ( unsigned ) hb_parni( 1 );
}

HB_FUNC( HBCI_FIXTURE_ENTRY_MARK )
{
   if( s_hbci_send && hb_parc( 1 ) && hb_parc( 2 ) )
      fprintf( stderr, "hbci-enter %u %s %s\n", s_hbci_send, hb_parc( 1 ), hb_parc( 2 ) );
}

static void hbciSelected( PHB_SYMB selector, PHB_SYMB selected, const HB_STACK_STATE * state )
{
   if( s_hbci_send && strcmp( selector->szName, "RESULT" ) == 0 )
      fprintf( stderr, "hbci-select %u %s %s %u %u\n",
               s_hbci_send, selector->szName, selected->szName,
               ( unsigned ) state->uiClass, ( unsigned ) state->uiMethod );
}

static void hbciPCode( PHB_SYMB symbol, HB_USHORT slot, HB_SIZE offset )
{
   if( s_hbci_send && strcmp( symbol->szName, "__OBJSENDMSG" ) == 0 )
      fprintf( stderr, "hbci-pcode %u %s %u %" HB_PFS "u\n",
               s_hbci_send, symbol->szName, ( unsigned ) slot, offset );
}
