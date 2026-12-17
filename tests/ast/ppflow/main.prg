#define DESTINO Um
#xcommand TROCAR <id> => #undef DESTINO ; #define DESTINO <id>
#xcommand MOSTRAR => OutStd( LER(), hb_eol() )
#xtranslate LER() => DESTINO()
#xcommand INDIRETA <id> => OutStd( Eval( &( "{|| " + <"id"> + "() }" ) ), hb_eol() )

PROCEDURE Main()
   MOSTRAR
   #include "switch.ch"
   MOSTRAR
   #xtranslate LER() => Tres()
   MOSTRAR
   #xuntranslate LER() =>
   MOSTRAR
   TROCAR Um
   #include "use.ch"
   INDIRETA Dois
   OutStd( Depois(), hb_eol() )
   RETURN

STATIC FUNCTION Depois()
   RETURN LER()

FUNCTION Um()
   RETURN 1

FUNCTION Dois()
   RETURN 2

FUNCTION Tres()
   RETURN 3
