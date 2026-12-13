/* Compile only. Never call Eval on the returned block. */
PROCEDURE Main()
   LOCAL bCompiled := hb_macroBlock( hb_MemoRead( "input.txt" ) )
   OutStd( ValType( bCompiled ) + hb_eol() )
   RETURN
