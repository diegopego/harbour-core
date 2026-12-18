#xtranslate LIB_ACTIVE( <x> ) => ( <x> == "A" )
#xtranslate LIB_TEST( <condition> ) => ( <condition> .AND. LIB_ACTIVE( "A" ) )
