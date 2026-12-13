PROCEDURE Main()
   m->FreshName := 3
   OutStd( __mvScope("FreshName"), __mvGet("FreshName"), hb_eol() )
   __mvPut( "AnotherName", 4 )
   OutStd( __mvScope("AnotherName"), __mvGet("AnotherName"), hb_eol() )
   RETURN
