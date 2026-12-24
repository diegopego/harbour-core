#include "hbhrb.ch"

REQUEST QOUT, HB_MTVM

PROCEDURE Main( cFile )
   BEGIN SEQUENCE WITH {| oErr | Break( oErr ) }
      hb_hrbRun( HB_HRB_BIND_FORCELOCAL, cFile )
   RECOVER
      ErrorLevel( 1 )
   END SEQUENCE
RETURN
