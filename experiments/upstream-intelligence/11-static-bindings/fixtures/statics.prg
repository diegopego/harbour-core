STATIC shared := 10

FUNCTION UP11_A()
   STATIC count := 1
   Shared := SHARED + 1
   Count := COUNT + 1
   RETURN { shared, count }

FUNCTION UP11_B()
   STATIC count := 100
   Shared := SHARED + 2
   Count := COUNT + 10
   RETURN { shared, count }

PROCEDURE UP11_Reset()
   SHARED := 10
   RETURN

FUNCTION UP11_Shadow( shared )
   RETURN Shared
