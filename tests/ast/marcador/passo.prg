#define CONTADOR 1
#xcommand GRAVAR <n> => #undef CONTADOR ; #define CONTADOR <n>
#xcommand AVANCAR => <@> GRAVAR ( CONTADOR + 1 )
PROCEDURE Main()
   AVANCAR
   OutStd( CONTADOR, hb_eol() )
   RETURN

FUNCTION Gravar( n )
   RETURN n
