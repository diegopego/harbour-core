#include "dispatch.ch"

PROCEDURE Main( cExternal )
   LOCAL cName := "Dyn" + "Price"
   LOCAL cCall := "DynPrice( 7 )"
   LOCAL cBlock := "{|x| DynPrice( x ) }"
   LOCAL bLate := hb_macroBlock( cCall )
   LOCAL bBuilt := &( cBlock )
   LOCAL bFactory := hb_macroBlock( cBlock )
   LOCAL cAlias := SERVICE_NAME
   Report( "eval-name", {|| Eval( "DynPrice", 7 ) } )
   Report( "eval-code", {|| Eval( "DynPrice( 7 )" ) } )
   Report( "eval-symbol", {|| Eval( __dynsN2Sym( cName ), 7 ) } )
   Report( "exec-symbol", {|| __dynsN2Sym( cName ):Exec( 7 ) } )
   Report( "do-name", {|| Do( cName, 7 ) } )
   Report( "do-code", {|| Do( cCall ) } )
   Report( "array", {|| hb_ExecFromArray( cAlias, { 7 } ) } )
   Report( "array-packed", {|| hb_ExecFromArray( { "DynPrice", 7 } ) } )
   Report( "macro-call", {|| InvokeName( cName ) } )
   Report( "macro-expression", {|| &( cCall ) } )
   Report( "macro-built-block", {|| Eval( bBuilt, 7 ) } )
   Report( "compiled-expression", {|| Eval( bLate ) } )
   Report( "block-factory", {|| ValType( Eval( bFactory ) ) } )
   Report( "nested-eval", {|| Eval( Eval( bFactory ), 7 ) } )
   Report( "literal-block", {|| Eval( {|x| DynPrice( x ) }, 7 ) } )
   SHOW NAMED DynPrice WITH 7
   IF ! Empty( cExternal )
      Report( "external", {|| Do( cExternal, 7 ) } )
   ENDIF
   RETURN

STATIC PROCEDURE Report( cLabel, bTest )
   LOCAL oErr, xResult
   BEGIN SEQUENCE WITH {|e| Break( e ) }
      xResult := Eval( bTest )
      OutStd( cLabel + "=" + hb_ValToStr( xResult ) + hb_eol() )
   RECOVER USING oErr
      OutStd( cLabel + "=ERR" + hb_ntos( oErr:subCode ) + hb_eol() )
   END SEQUENCE
   RETURN

FUNCTION DynPrice( n )
   RETURN n * 2

FUNCTION DynOther( n )
   RETURN n * 3

STATIC FUNCTION InvokeName( cName )
   RETURN &cName.( 7 )
