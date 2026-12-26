#include "hbclass.ch"

PROCEDURE Main()
   LOCAL o := Meter()
   o:Update()
   OutStd( o:nPos )
   RETURN

CREATE CLASS Meter
   VAR nPos INIT 1
   METHOD Update()
   METHOD Step( n )
ENDCLASS

METHOD Update() CLASS Meter
   ::nPos := ::Step( ::nPos )
   RETURN NIL

METHOD Step( n ) CLASS Meter
   RETURN n + 2
