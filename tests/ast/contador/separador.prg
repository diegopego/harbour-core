#define CONTADOR 1
#xcommand GRAVAR <n> => #undef CONTADOR ; #define CONTADOR <n>
#xcommand AVANCAR => ; GRAVAR ( CONTADOR + 1 )

PROCEDURE Main()
   #include "contar.ch"
#if CONTADOR != 5
   #error contador incorreto
#endif
   RETURN
