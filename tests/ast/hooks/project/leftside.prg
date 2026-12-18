#include "dispatch.ch"
FUNCTION LeftSide()
   SHARED CALL
   RETURN Price()
STATIC FUNCTION Price()
   RETURN "L"
