DECLARE UHttpd Run( hConfig )
FUNCTION Scope( oServer AS CLASS UHttpd )
   LOCAL a := {| oServer | oServer:Run( 1 ) }
   LOCAL b := {|| oServer:Run( 2 ) }
   LOCAL c := {| x AS CLASS UHttpd | x:Run( 3 ) }
   RETURN { a,b,c,oServer:Run( 4 ) }
