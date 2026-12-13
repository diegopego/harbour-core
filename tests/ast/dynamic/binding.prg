PROCEDURE Main()
   LOCAL bEarly, bLate, bCompiled, bBlock
   PRIVATE cExpr := "DynPrice(7)"
   bEarly := {|| &cExpr }
   bLate := {|| &( cExpr ) }
   bCompiled := hb_macroBlock( cExpr )
   bBlock := &( "{|| " + cExpr + " }" )
   cExpr := "DynOther(7)"
   OutStd( Eval( bEarly ), Eval( bLate ), Eval( bCompiled ), Eval( bBlock ), hb_eol() )
   RETURN
FUNCTION DynPrice( n )
   RETURN n * 2
FUNCTION DynOther( n )
   RETURN n * 3
