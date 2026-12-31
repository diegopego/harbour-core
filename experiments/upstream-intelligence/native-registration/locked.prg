#include "hboo.ch"
PROCEDURE Main()
   LOCAL h := __clsNew( "BASALT", 0 )
   LOCAL o
   __clsAddMsg( h, "Hue", @Light(), HB_OO_MSG_METHOD )
   __clsAddMsg( h, "Hue", @Dark(), HB_OO_MSG_METHOD )
   __clsLock( h )
   __clsAddMsg( h, "Hue", @Light(), HB_OO_MSG_METHOD )
   o := __clsInst( h )
   OutStd( o:Hue() )
   RETURN

STATIC FUNCTION Light()
   RETURN "L"
STATIC FUNCTION Dark()
   RETURN "D"
