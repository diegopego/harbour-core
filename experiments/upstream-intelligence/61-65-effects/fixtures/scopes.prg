PROCEDURE Scopes()
   LOCAL worker, result
   LOCAL move := {|| dbSelectArea( "TWO" ) }
   MEMVAR shadow, amount
   PUBLIC shadow := 3
   PRIVATE amount := 12
   ? Hidden(), shadow
   ? Tick(), Tick()
   ? PerThread()
   worker := hb_threadStart( @PerThread() )
   hb_threadJoin( worker, @result )
   ? result, PerThread()
   dbCreate( "one", { { "AMOUNT", "N", 6, 0 } }, "DBFNTX", .T., "ONE" )
   dbAppend()
   ONE->amount := 11
   ? FieldValue9(), amount, Ambiguous()
   dbCreate( "two", { { "OTHER", "N", 6, 0 } }, "DBFNTX", .T., "TWO" )
   dbSelectArea( "ONE" )
   ? Select(), Switch9( move ), Select()
   dbCloseAll()
   RETURN

STATIC FUNCTION Hidden()
   PRIVATE shadow := 6
   RETURN ReadIt()

STATIC FUNCTION ReadIt()
   MEMVAR shadow
   RETURN shadow

STATIC FUNCTION FieldValue9()
   FIELD amount
   RETURN amount

STATIC FUNCTION Ambiguous()
   RETURN amount

STATIC FUNCTION Tick()
   STATIC n := 0
   n := NextTick( n )
   RETURN n

STATIC FUNCTION PerThread()
   THREAD STATIC n := 0
   n := NextTick( n )
   RETURN n

STATIC FUNCTION Switch9( move )
   LOCAL old := Select(), now
   Eval( move )
   now := Select()
   dbSelectArea( old )
   RETURN now

STATIC FUNCTION NextTick( n )
   RETURN n + 1
