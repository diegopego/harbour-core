#ifndef DEMO_NOMINAL_CH
#define DEMO_NOMINAL_CH
#xcommand DECLARE TYPE <!name!> AS NUMERIC [<add: ADDITIVE>] => ;
   <-name-> ; #xtranslate AS <name> => AS NUMERIC ; ;
   #xtranslate NOVO <name>( \<x> ) => ( \<x> )
#xtranslate BASE NUMERICA( <x> ) => <-x-> ( <x> )
#endif
