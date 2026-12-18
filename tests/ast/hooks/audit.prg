PROCEDURE Main( cPath )
   IF ! OnExpression( cPath, {| tree, sources, expansions | Audit( tree, sources, expansions ) } )
      ErrorLevel( 1 )
   ENDIF
   RETURN

// Application policy. Report writes introduced by commands from the business header.
STATIC PROCEDURE Audit( tree, sources, expansions )
   LOCAL expansion, rule, useSite
   IF tree[ "kind" ] == "binary" .AND. tree[ "op" ] == "ASSIGN" .AND. tree[ "left" ][ "kind" ] == "variable" .AND. ;
      hb_HHasKey( expansions, tree[ "expansion" ] )
      expansion := expansions[ tree[ "expansion" ] ]
      IF expansion[ "type" ] == "command" .AND. hb_HHasKey( sources, expansion[ "rule" ] ) .AND. ;
         hb_HHasKey( sources, expansion[ "caller" ] )
         rule := sources[ expansion[ "rule" ] ]
         useSite := sources[ expansion[ "caller" ] ]
         IF hb_FNameNameExt( rule[ "file" ] ) == "business.ch"
            OutStd( useSite[ "file" ] + ":" + hb_ntos( useSite[ "line" ] ) + ;
               " WRITE " + tree[ "left" ][ "name" ] + " via " + rule[ "file" ] + ;
               ":" + hb_ntos( rule[ "line" ] ) + hb_eol() )
         ENDIF
      ENDIF
   ENDIF
   RETURN
