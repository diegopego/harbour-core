PROCEDURE TestLoops( aValues, aKeys )
   LOCAL x, k, inner
   FOR EACH x, k IN aValues, aKeys DESCEND
      FOR EACH inner IN { 2 + 3 * 4 }
         OutStd( x, k, inner )
      NEXT inner
   NEXT
   FOR EACH x IN aValues
   END
   RETURN
