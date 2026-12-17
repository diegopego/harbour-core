#define CONTADOR 1
#xcommand GRAVAR <n> => #undef CONTADOR ; #define CONTADOR <n>
#xtranslate PROXIMO( 1 ) => 2
#xtranslate PROXIMO( 2 ) => 3
#xtranslate PROXIMO( 3 ) => 4
#xtranslate PROXIMO( 4 ) => 5
#define AVANCAR GRAVAR PROXIMO( CONTADOR )

PROCEDURE Main()
   #include "contar.ch"
#if CONTADOR != 5
   #error contador incorreto
#endif
   RETURN
