PROCEDURE Main()
   LOCAL x := 40
   LOCAL y := 2
   PRIVATE px := x, py := y
   ? "ADD", AddValues( x, y ), 40 + 2, &( "px + py" )
   IF AddValues( x, y ) != 42 .OR. &( "px + py" ) != 42
      ErrorLevel( 1 )
   ENDIF
RETURN

STATIC FUNCTION AddValues( x, y )
RETURN x + y
