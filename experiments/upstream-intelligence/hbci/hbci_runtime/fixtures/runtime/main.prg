PROCEDURE Main()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   LOCAL nLocal := 40
   LOCAL cText := "{|n|n + "
   LOCAL bMacro := &( cText + "2}" )
   LOCAL bConst := &( "{|n|n + 3}" )
   LOCAL bExtended := MakeExtended( 4 )
   LOCAL bNested := Eval( MakeNested( 5 ) )
   LOCAL bMixed := MakeMixed( "2 + 3" )

   ? "chain-main", b, a
   ? "chain", a + 20
   ? "captures", Eval( MakeBlock( 4 ) ), Eval( bExtended ), Eval( bNested )
   ? "macro", Eval( bMacro, 10 ), Eval( bConst, 10 ), &( "10 + 4" )
   ? "mixed-capture", Eval( bMixed ), Eval( bMixed )
   ? "macro-api", Eval( hb_macroBlock( "2 + 3" ) )
   ? "macro-private", MacroScope( nLocal )
   CheckPrograms()
   CheckClasses()
   RETURN

STATIC FUNCTION MakeBlock( nParam )
   LOCAL nLocal := 30
   RETURN {|| nLocal + nParam }

STATIC FUNCTION MakeExtended( nParam )
   LOCAL nLocal := 30
   RETURN {||
      nLocal++
      RETURN nLocal + nParam
   }

STATIC FUNCTION MakeNested( nParam )
   LOCAL nLocal := 30
   RETURN {|| {|| nLocal + nParam } }

STATIC FUNCTION MakeMixed( cText )
   LOCAL nLocal := 40
   RETURN {|| nLocal += &( cText ) }

STATIC FUNCTION MacroScope( nParam )
   LOCAL nValue := nParam
   LOCAL bError := ErrorBlock( {|oError| Break( oError ) } )
   LOCAL xResult, oError
   PRIVATE nDifferent := 7
   ? "scope", nValue, Eval( &( "{|| nDifferent}" ) )
   BEGIN SEQUENCE
      xResult := Eval( &( "{|| nValue}" ) )
   RECOVER USING oError
      xResult := oError:Operation
   END SEQUENCE
   ErrorBlock( bError )
   RETURN xResult

STATIC PROCEDURE CheckPrograms()
   LOCAL cFixed := "FUNCTION VirtualLeaf( n )" + Chr( 10 ) + "RETURN n + 3"
   LOCAL cBuilt := "FUNCTION VirtualLeaf( n )" + Chr( 10 ) + "RETURN n + " + hb_ntos( 4 )
   OutStd( Chr( 10 ) + "source constant " + hb_SHA256( cFixed ) )
   RunModule( "constant", hb_compileFromBuf( cFixed, "harbour", "-n", "-q2" ) )
   OutStd( Chr( 10 ) + "source constructed " + hb_SHA256( cBuilt ) )
   RunModule( "constructed", hb_compileFromBuf( cBuilt, "harbour", "-n", "-q2" ) )
   RunModule( "file", hb_compileBuf( "harbour", "-n", "-q2", "virtual_file.prg" ) )
   RETURN

STATIC PROCEDURE RunModule( cLabel, cHRB )
   LOCAL pModule, aSymbols
   ? "compile", cLabel, HB_ISSTRING( cHRB )
   IF ! HB_ISSTRING( cHRB )
      ErrorLevel( 2 )
      QUIT
   ENDIF
   OutStd( Chr( 10 ) + "hrb " + cLabel + " " + hb_SHA256( cHRB ) )
   ? "registry-before", cLabel, hb_IsFunction( "VIRTUALLEAF" )
   pModule := hb_hrbLoad( cHRB )
   ? "loaded", cLabel, HB_ISPOINTER( pModule )
   ? "registry-loaded", cLabel, hb_IsFunction( "VIRTUALLEAF" )
   aSymbols := hb_hrbGetFunList( pModule )
   ? "symbol", cLabel, aSymbols[ 1 ]
   ? "execute", cLabel, hb_hrbDo( pModule, 10 )
   hb_hrbUnload( pModule )
   ? "unloaded", cLabel
   ? "registry-after", cLabel, hb_IsFunction( "VIRTUALLEAF" )
   RETURN
