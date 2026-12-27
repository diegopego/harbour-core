#include "profile.ch"

FUNCTION IndependentProfile()
   LOCAL a := Helper( 10 )
   LOCAL b := Helper( 20 )
   RETURN a + b

STATIC FUNCTION Helper( n )
   RETURN n + PROFILE_VALUE
