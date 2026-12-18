// One committed compiler stream per PRG. Module numbers follow argument order.
PROCEDURE Main( ... )
   LOCAL aPaths := hb_AParams(), aModules := {}, hExports := { => }
   LOCAL cPath, hModule, hSym, cName, hUse, aTargets, cStatus, nModule

   FOR EACH cPath IN aPaths
      hModule := { => }
      IF ! ReadRoutines( cPath, hModule )
         ErrorLevel( 1 )
         RETURN
      ENDIF
      AAdd( aModules, hModule )
      FOR EACH hSym IN hModule[ "routines" ]
         IF hSym[ "kind" ] == "public"
            cName := hSym[ "name" ]
            IF ! hb_HHasKey( hExports, cName )
               hExports[ cName ] := {}
            ENDIF
            AAdd( hExports[ cName ], { Len( aModules ), hSym[ "slot" ] } )
         ENDIF
      NEXT
   NEXT

   FOR EACH hModule IN aModules
      nModule := hModule:__enumIndex()
      FOR EACH hUse IN hModule[ "calls" ]
         hSym := hModule[ "routines" ][ hUse[ "slot" ] ]
         cName := hSym[ "name" ]
         cStatus := hSym[ "kind" ]
         aTargets := {}
         DO CASE
         CASE cStatus == "static" .OR. cStatus == "local"
            aTargets := { { nModule, hSym[ "slot" ] } }
         CASE cStatus == "external" .OR. cStatus == "public"
            aTargets := hb_HGetDef( hExports, cName, {} )
            IF Len( aTargets ) > 1
               cStatus := "ambiguous"
            ELSEIF Len( aTargets ) == 1
               cStatus := "project"
            ENDIF
         ENDCASE
         OutStd( hb_jsonEncode( { "module" => nModule, "name" => cName, ;
            "site" => hb_HGetDef( hModule[ "sources" ], hUse[ "origin" ], NIL ), ;
            "kind" => hUse[ "kind" ], "status" => cStatus, "targets" => aTargets } ) + hb_eol() )
      NEXT
   NEXT
   RETURN
