/* This hook is installed only in the private VM built for observe-runtime. */
static unsigned s_hbci_send;
static unsigned s_hbci_seq;
static const char * s_hbci_session;
static const char * s_hbci_artifact;

static void hbciRecord( const char * kind )
{
   fprintf( stderr, "hbci-vm 1 %s %s %u %u %s",
            s_hbci_session, s_hbci_artifact, ++s_hbci_seq, s_hbci_send, kind );
}

HB_FUNC( HBCI_FIXTURE_TRACE )
{
   if( hb_parl( 1 ) )
   {
      s_hbci_session = getenv( "HBCI_VM_SESSION" );
      s_hbci_artifact = getenv( "HBCI_VM_ARTIFACT" );
      if( s_hbci_session && s_hbci_artifact )
      {
         hbciRecord( "begin" );
         fputc( '\n', stderr );
      }
   }
   else if( s_hbci_session && s_hbci_artifact )
   {
      hbciRecord( "end" );
      fputc( '\n', stderr );
   }
}

HB_FUNC( HBCI_FIXTURE_SEND_MARK )
{
   unsigned send = ( unsigned ) hb_parni( 1 );
   if( s_hbci_session && s_hbci_artifact )
   {
      if( send )
         s_hbci_send = send;
      hbciRecord( send ? "send-begin" : "send-end" );
      fputc( '\n', stderr );
      s_hbci_send = send;
   }
}

HB_FUNC( HBCI_FIXTURE_ENTRY_MARK )
{
   if( s_hbci_send && hb_parc( 1 ) && hb_parc( 2 ) )
   {
      hbciRecord( "body" );
      fprintf( stderr, " %s\n", hb_parc( 1 ) );
      hbciRecord( "frame" );
      fprintf( stderr, " %s\n", hb_parc( 2 ) );
   }
}

static void hbciSelected( PHB_SYMB selector, PHB_SYMB selected, const HB_STACK_STATE * state )
{
   if( s_hbci_send && strcmp( selector->szName, "RESULT" ) == 0 )
   {
      hbciRecord( "selection" );
      fprintf( stderr, " %s %s %u %u\n",
               selector->szName, selected->szName,
               ( unsigned ) state->uiClass, ( unsigned ) state->uiMethod );
   }
}

static void hbciPCode( PHB_SYMB symbol, HB_USHORT slot, HB_SIZE offset )
{
   if( s_hbci_send && strcmp( symbol->szName, "__OBJSENDMSG" ) == 0 )
   {
      hbciRecord( "pcode" );
      fprintf( stderr, " %s %u %" HB_PFS "u\n", symbol->szName, ( unsigned ) slot, offset );
   }
}
