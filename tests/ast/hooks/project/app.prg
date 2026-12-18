#include "dispatch.ch"
PROCEDURE Main()
   LOCAL p := @Price()
   DISPATCH LeftSide
   DISPATCH RightSide
   SHARED CALL
   DO Finish
   OutStd( Eval( p ) )
   RETURN
