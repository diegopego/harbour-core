// Run the exact HRBs produced by each compiler probe.
#include "hbhrb.ch"

REQUEST OutStd

PROCEDURE Main( cMain, cLibrary )
   LOCAL library

   ErrorBlock( {|error| Fail( error ) } )
   IF ! Empty( cLibrary )
      library := hb_hrbLoad( cLibrary )
   ENDIF
   hb_hrbRun( HB_HRB_BIND_LOCAL, cMain )
   IF library != NIL
      hb_hrbUnload( library )
   ENDIF
   RETURN

STATIC PROCEDURE Fail( error )
   OutErr( error:Description, " ", error:Operation, hb_eol() )
   ErrorLevel( 1 )
   QUIT
