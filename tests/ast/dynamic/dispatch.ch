#define SERVICE_NAME "DynPrice"
#xcommand SHOW NAMED <fn> WITH <arg> => Report( "header", {|| Do( <"fn">, <arg> ) } )
