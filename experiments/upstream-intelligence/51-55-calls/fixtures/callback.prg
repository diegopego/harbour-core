/* Reviewed standalone fixture. Execute only inside the isolated reproducer. */
PROCEDURE Main()
   ? "result", Apply( @Called(), {|| BlockBody() } )
   Take( @NeverCalled() )
   RETURN

STATIC FUNCTION Apply( pProcedure, bBlock )
   RETURN pProcedure:Exec() + Eval( bBlock )

STATIC PROCEDURE Take( pProcedure )
   HB_SYMBOL_UNUSED( pProcedure )
   RETURN

STATIC FUNCTION Called()
   ? "body", "CALLED"
   RETURN 13

STATIC FUNCTION BlockBody()
   ? "body", "BLOCKBODY"
   RETURN 17

STATIC FUNCTION NeverCalled()
   ? "body", "NEVERCALLED"
   RETURN 19
