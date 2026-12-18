#ifndef PM_COMPOSTO_CH
#define PM_COMPOSTO_CH
#ifndef PM_EXPLICIT_FIELDS
#error defina PM_EXPLICIT_FIELDS antes dos cabecalhos
#endif
#include "registro.ch"

// Only a unary variant can project an entire payload.
#xcommand PM_KNOWN <!t!> => #error tipo interno desconhecido <t>
#xcommand CONTEM <!t!> <!v!>( <!f!> ) AS <!inner!> => PM_UNARY <t> <v> ( <f> ) <inner>
#xcommand PM_UNARY <!t!> <!v!> ( <!f!> ) <!inner!> => #error assinatura invalida <t> <v> <f>
#xcommand PM_LINK <!t!> <!v!> <key> <!inner!> => ;
   PM_KNOWN <inner> ; PM_ONCE <t> <v> ; #xcommand PM_ONCE <t> <v> => #error contrato duplicado <t> <v> ; ;
   #xcommand PM_EXPECT <t> <v> <inner> => ; ;
   #xtranslate PM_PAYLOAD( <t>, <v>, <inner> ) => <key>
#xtranslate PM_PATH( <!r!>, <key>, <field> ) => <r>\[ <key> \]\[ <field> \]
#xcommand PM_EXPECT <!t!> <!v!> <!inner!> => #error contrato ausente <t> <v> <inner>
#xcommand PM_ONCE <!t!> <!v!> =>

#xcommand RAMO <!v!>( <!inner!>( <!a!> [, <!as!>] ) ) => ;
   ; PM_COMPOSE <v> <inner> ( <a> [, <as>] ) : PM_STACK
#xcommand PM_COMPOSE <!v!> <!inner!> ( <fields,...> ) : <!r!>, <rest,...> => ;
   PM_USE <v>, <r>, <rest> ; PM_EXPECT PM_TYPE( <r> ) <v> <inner> ; ;
   PM_RECORD <inner> ( <fields> ) <r> PM_PAYLOAD( PM_TYPE( <r> ), <v>, <inner> )
#xcommand PM_RECORD <!inner!> ( <fields,...> ) <!r!> <key> => #error campos invalidos <inner>
// The generated record rule supplies canonical field names, in declaration order.
#xcommand PM_PROJECT <type> , <!r!> <key> : <!a!> [, <!as!>] => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> [, <as>] ; ;
   #xtranslate CAMPO( <a> ) => PM_PATH( <r>, <key>, PM_WIRE( <type>, #<a> ) ) [; #xtranslate CAMPO( <as> ) => PM_PATH( <r>, <key>, PM_WIRE( <type>, #<as> ) )]

// A single field must not repeat the optional group via <r> and <key>.
#xcommand PM_PROJECT <type> , <!r!> <key> : <!a!> => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> ; ;
   #xtranslate CAMPO( <a> ) => PM_PATH( <r>, <key>, PM_WIRE( <type>, #<a> ) )

#xcommand RAMO <!v!>( MATCH <!child!> AS <!inner!> ) => ;
   ; PM_NEST <v> <child> <inner> : PM_STACK
#xcommand PM_NEST <!v!> <!child!> <!inner!> : <!r!>, <rest,...> => ;
   PM_USE <v>, <r>, <rest> ; PM_EXPECT PM_TYPE( <r> ) <v> <inner> ; ;
   <child> := PM_GET( <r>, PM_PAYLOAD( PM_TYPE( <r> ), <v>, <inner> ) ) ; MATCH <child> AS <inner>
#endif
