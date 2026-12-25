FUNCTION Escape( outer )
   LOCAL saved := 7
   RETURN {| own | own + saved + saved + outer }
