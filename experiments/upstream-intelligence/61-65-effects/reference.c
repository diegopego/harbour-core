
/* Read-only, synchronous consumer. One record per resolved local reference.
 * The fixture associates the trace with a single compilation batch. */
static void log_reference( const HBCI8B_EVENT * event, void * cargo )
{
   fprintf( stderr, "HBCI9\t%s\t%ld\t%s\n", ( const char * ) cargo, event->a, event->name );
}

void reference_event( const char * function, int slot, const char * name )
{
   HBCI8B_EVENT event = { 'A', 0, 0, 0, { 0 } };
   event.a = slot;
   hb_strncpy( event.name, name, sizeof( event.name ) - 1 );
   log_reference( &event, ( void * ) ( function ? function : "<block>" ) );
}
