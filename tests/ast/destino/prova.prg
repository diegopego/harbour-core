#define DESTINO Um

#xcommand TROCAR <id> => #undef DESTINO ; #define DESTINO <id>

#xcommand MOSTRAR => OutStd( LER(), hb_eol() )

#xtranslate LER() => DESTINO()

PROCEDURE Main()
   MOSTRAR
   #include "switch.ch"
   TROCAR Um
   #include "use.ch"
   RETURN

FUNCTION Um()
   RETURN 1

FUNCTION Dois()
   RETURN 2

FUNCTION Tres()
   RETURN 3
