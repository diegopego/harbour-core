#include "hbclass.ch"

PROCEDURE Main()
   OutStd( Through( LeftBox() ), Through( RightBox() ), Through( ChildBox() ), ChildBox():ViaSelf() )
   RETURN

STATIC FUNCTION Through( o )
   RETURN o:Value()

CREATE CLASS LeftBox
   METHOD Value()
   METHOD ViaSelf()
ENDCLASS

CREATE CLASS RightBox
   METHOD Value()
ENDCLASS

CREATE CLASS ChildBox FROM LeftBox
   METHOD Value()
ENDCLASS

METHOD Value() CLASS LeftBox
   RETURN "L"

METHOD ViaSelf() CLASS LeftBox
   RETURN ::Value()

METHOD Value() CLASS RightBox
   RETURN "R"

METHOD Value() CLASS ChildBox
   RETURN "C"
