#ifndef DEMO_NOMINAL_CH
#define DEMO_NOMINAL_CH
#xcommand DECLARE TYPE <!name!> AS NUMERIC [<add: ADDITIVE>] => ;
   <-name-> ; #xtranslate AS <name> => AS NUMERIC ; ;
   #xtranslate NOVO <name>( \<x> ) => ( \<x> )
#xcommand DECLARE TYPE <!name!> AS NUMERIC REQUIRE RANGE <low> TO <high> => ;
   <-name-> ; #xtranslate AS <name> => AS NUMERIC ; ;
   #xtranslate NOVO <name>( \<x> ) => ( \<x> ) ; ;
   #xtranslate VALIDAR <name>( \<x> ) => ( PMRangeCheck( \<x>, <low>, <high>, #<name> ) )
#xcommand DECLARE TYPE <!name!> AS NUMERIC REQUIRE RANGE <low> TO <high> ERROR ID <!code!> => ;
   <-name-> ; #xtranslate AS <name> => AS NUMERIC ; ;
   #xtranslate NOVO <name>( \<x> ) => ( \<x> ) ; ;
   #xtranslate VALIDAR <name>( \<x> ) => ( PMRangeCheck( \<x>, <low>, <high>, #<code> ) )
#xtranslate BASE NUMERICA( <x> ) => <-x-> ( <x> )
#endif
