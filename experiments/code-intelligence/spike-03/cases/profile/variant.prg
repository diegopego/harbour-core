#include "profile.ch"

PROCEDURE Variant()
   PROFILE_TARGET()
   RETURN

#ifdef OWN_WORKER
STATIC PROCEDURE Worker()
   OutStd( "s" )
   RETURN
#endif
