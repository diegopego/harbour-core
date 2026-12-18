// Select a compiler declaration ID within one successful event stream.
PROCEDURE Main( cPath, cId )
   LOCAL nId := Val( cId )
   IF ! OnBinding( cPath, {| binding, decl, sources | ShowUse( nId, binding, decl, sources ) } )
      ErrorLevel( 1 )
   ENDIF
   RETURN

STATIC PROCEDURE ShowUse( nId, binding, decl, sources )
   LOCAL site
   IF ! ( decl == NIL ) .AND. decl[ "symbol" ] == nId
      site := hb_HGetDef( sources, binding[ "origin" ], NIL )
      IF ! ( site == NIL )
         OutStd( hb_jsonEncode( { decl[ "owner" ], site[ "file" ], binding[ "captured" ], ;
            site[ "line" ], site[ "column" ], binding[ "node" ] } ) + hb_eol() )
      ENDIF
   ENDIF
   RETURN
