PROCEDURE Main()
   LOCAL a := __pp_Init( NIL, "" )
   LOCAL b := __pp_Init( NIL, "" )
   __pp_AddRule( a, "#define ALVO Um" )
   __pp_AddRule( b, "#define ALVO Dois" )
   OutStd( __pp_Process( a, "ALVO()" ), __pp_Process( b, "ALVO()" ), hb_eol() )
   __pp_Reset( a )
   OutStd( __pp_Process( a, "ALVO()" ), __pp_Process( b, "ALVO()" ), hb_eol() )
   RETURN
