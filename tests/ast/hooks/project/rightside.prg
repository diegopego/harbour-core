#include "dispatch.ch"
FUNCTION RightSide()
   SHARED CALL
   RETURN Price()
STATIC FUNCTION Price()
   RETURN "R"
