#include "graph.ch"

PROCEDURE Main()
   ? Walk(), Other()
   RETURN

FUNCTION Walk()
   LOCAL uUnused := @Unused()
   LOCAL bResult := {|| LocalLeaf() }
   Sink( @LocalLeaf(), {|| LocalLeaf() } )
   Eval( bResult )
   RETURN LocalLeaf() + LocalLeaf() + VIA_HEADER + LeftBranch() + RightBranch()

STATIC FUNCTION LocalLeaf()
   RETURN 1

STATIC FUNCTION LeftBranch()
   RETURN Common() + RightBranch()

STATIC FUNCTION RightBranch()
   RETURN Common() + LeftBranch()

STATIC FUNCTION Common()
   RETURN Common()

STATIC FUNCTION Unused()
   RETURN 0

STATIC PROCEDURE Sink( pRef, bBlock )
   HB_SYMBOL_UNUSED( pRef )
   Eval( bBlock )
   RETURN
