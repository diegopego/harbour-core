#define ALVO 42
#xcommand CAPTURAR <x> => OutStd( #<x>, hb_eol() )
#xcommand IMEDIATO => CAPTURAR ALVO
#xcommand ADIADO => ; CAPTURAR ALVO

PROCEDURE Main()
   IMEDIATO
   ADIADO
   RETURN
