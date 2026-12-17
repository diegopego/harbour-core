DECLARE UHttpd Run( hConfig )
FUNCTION Extended()
   RETURN {| n, x AS CLASS UHttpd |
      RETURN x:Run( n )
   }
