#define APPLY( x ) WRAP( x )
#define WRAP( x ) x + x
#command SHOWVALUE <x> => OutStd( <x> )
#xcommand EXACTSHOW <x> => OutStd( <x> )
#translate LONGVALUE => 3
#xtranslate EXACTVALUE => 4

PROCEDURE Main()
   SHOW APPLY( 2 )
   EXACTSHOW LONG
   EXAC( 5 )
   OutStd( EXACTVALUE, "EXAC", EXAC )
   RETURN
