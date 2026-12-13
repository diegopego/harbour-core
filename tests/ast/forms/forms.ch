#xcommand RUN DIRECT <fn> WITH <x> => Show( "ch-direct", Eval( @<fn>(), <x> ) )
#xcommand RUN TEXT <fn> WITH <x> => Show( "ch-text", Do( <"fn">, <x> ) )
#xcommand RUN BLOCK <exp> => Show( "ch-block", Eval( <{exp}> ) )
