#pragma ALLOWOBJECTS( ON )

FUNCTION DifferenceInCents( nLeft, nRight )
   LOCAL mLeft := Money():new( nLeft )
   LOCAL mRight := Money():new( nRight )
   LOCAL mResult := mLeft - mRight
   RETURN mResult:nValue
