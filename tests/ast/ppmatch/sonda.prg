PROCEDURE Main()
   LOCAL pp := __pp_Init( ".", "" )
   LOCAL linha
   LOCAL linhas := { "BEGIN SEQUENCE NAMED Pedido", ;
                     "BEGIN SEQUENCE NAMED Item", ;
                     "RECOVER", ;
                     "END SEQUENCE NAMED Item", ;
                     "END SEQUENCE NAMED Pedido" }
   __pp_AddRule( pp, '#include "blocos.ch"' )
   FOR EACH linha IN linhas
      __pp_Process( pp, linha )
      OutStd( linha, "->", __pp_Process( pp, "PP_PILHA" ), hb_eol() )
   NEXT
   RETURN
