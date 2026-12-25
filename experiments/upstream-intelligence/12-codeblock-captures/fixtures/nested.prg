FUNCTION Nested()
   LOCAL saved := 40
   RETURN {| | {| own | saved + own } }
