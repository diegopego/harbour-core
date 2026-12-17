#include "total.ch"

PROCEDURE Main()
   OutStd( TOTAL, hb_eol() )
#ifdef COM_TAXA
   SOMAR Taxa
   OutStd( TOTAL, hb_eol() )
#endif
   SOMAR Desconto
   OutStd( TOTAL, hb_eol() )
   RETURN
