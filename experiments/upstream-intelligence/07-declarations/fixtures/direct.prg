PROCEDURE Before
   MiXeD( 1 )
   RETURN

FUNCTION MiXeD( n )
   IF n > 0
      RETURN mixed( n - 1 )
   ENDIF
   RETURN 0

STATIC PROCEDURE After( n )
   Mixed( n )
   RETURN

STATIC FUNCTION sTeP
   RETURN 1

INIT PROCEDURE StartUp
   RETURN
