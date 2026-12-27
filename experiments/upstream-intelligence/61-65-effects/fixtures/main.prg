PROCEDURE Main()
   LOCAL x := 4
   ? x
   Relay( x, x, .T. )
   ? x
   Relay( @x, @x, .F. )
   ? x
   Relay( @x, @x, .T. )
   ? x
   RETURN
