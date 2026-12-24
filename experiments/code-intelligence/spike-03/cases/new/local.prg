#include "join.ch"

PROCEDURE Main()
   LOCAL n := 5
   LOCAL Worker := "Worker()"
   // Worker()
#ifdef ABSENT
   Worker()
#endif
   OutStd( IIF( .T., "folded", Worker() ), "|" )
   OutStd( Worker(), "|", PublicUse(), "|" )
   OutStd( IIF( .T., 2, {|| Worker() + n } ), IIF( .T., "", JOINFN( Work, er ) ), "|" )
   JOINCALL Work, er
   OutStd( Worker )
   RETURN

STATIC FUNCTION Worker()
   RETURN 11
