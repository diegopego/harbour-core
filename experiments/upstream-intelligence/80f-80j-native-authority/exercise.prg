PROCEDURE Exercise()
   LOCAL v := 1, cb := {| n | n + 3 }
   STATIC s := 7
   OutStd( CountArgs(), CountArgs( 1,, 3 ), CountArgs( 1, NIL, 3 ), Eval( cb, v ) )
   DO Change WITH @v, @v
   OutStd( v )
   Change( @s, @s )
   OutStd( s )
   BEGIN SEQUENCE WITH {| err | Break( err ) }
      Bad( "x" )
   RECOVER
      OutStd( "caught" )
   END SEQUENCE
   dbCreate( "probe", { { "VAL", "N", 4, 0 } }, "DBFNTX", .T., "LAB" )
   dbAppend()
   LAB->VAL := 17
   OutStd( LAB->VAL )
   dbCloseAll()
   RETURN

FUNCTION CountArgs( ... )
   RETURN PCount()

PROCEDURE Change( left, right )
   left := right + 1
   right := left + 1
   RETURN

FUNCTION Bad( n )
   RETURN n + 1
