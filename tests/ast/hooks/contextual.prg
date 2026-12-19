PROCEDURE Main()
   LOCAL step := 2, to := 5, i
   FOR i := 1 TO to STEP step
      OutStd( hb_ntos( i ) )
   NEXT i
   FOR step := 1 TO 2
   NEXT step
   FOR to := 1 TO 2
   NEXT to
   RETURN
