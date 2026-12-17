#define DESTINO Um
#xcommand TROCAR <id> => #undef DESTINO ; #define DESTINO <id>
#xcommand MOSTRAR => OutStd( LER(), hb_eol() )
#xtranslate LER() => DESTINO()

#xtranslate PROXIMO( Um ) => Dois
#xtranslate PROXIMO( Dois ) => Tres
#xtranslate PROXIMO( Tres ) => Quatro
#xtranslate PROXIMO( Quatro ) => Cinco
#xcommand AVANCAR => ; TROCAR PROXIMO( DESTINO )

PROCEDURE Main()
   MOSTRAR
   AVANCAR
   MOSTRAR
   AVANCAR
   MOSTRAR
   AVANCAR
   MOSTRAR
   AVANCAR
   MOSTRAR
   RETURN

FUNCTION Um()
   RETURN 1

FUNCTION Dois()
   RETURN 2

FUNCTION Tres()
   RETURN 3

FUNCTION Quatro()
   RETURN 4

FUNCTION Cinco()
   RETURN 5
