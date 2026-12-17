/* Test only. Inserted into a temporary classes.c after hb_clsValidScope.
 * Capture the resolved entry, including possible scope redirection. */
#include <stdio.h>

static PHB_SYMB dispatchProbe( PMETHOD method, PHB_STACK_STATE frame,
                               PHB_ITEM object, PHB_SYMB message )
{
   PHB_SYMB target = hb_clsValidScope( method, frame );
   if( target && target != &s___msgScopeErr && frame->uiClass && frame->uiMethod )
   {
      PMETHOD entry = s_pClasses[ frame->uiClass ]->pMethods + frame->uiMethod;
      const char * owner = hb_clsName( entry->uiSprClass );
      const char * receiver = hb_clsName( hb_objGetClassH( object ) );
      char caller[ 2 * HB_SYMBOL_NAME_LEN + 5 ] = { 0 };
      HB_USHORT line = 0;
      hb_procinfo( 1, caller, &line, NULL );
      fprintf( stderr, "SEND\t%s\t%u\t%s\t%s\t%s\t%s\n",
               caller, ( unsigned ) line, receiver ? receiver : "?",
               hb_clsName( frame->uiClass ), message->szName, owner ? owner : "?" );
   }
   return target;
}
