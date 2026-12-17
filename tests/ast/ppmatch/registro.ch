#ifndef DEMO_REGISTRO_CH
#define DEMO_REGISTRO_CH
#include "match.ch"

// Extract the variant list separately from the constructor signatures.
#xcommand UNION <!t!> = <v> [, <vs>] => ;
   ; PM_DECL <t> = PM_TAG <v> [, PM_TAG <vs>] ; ;
   PM_CTOR <t> <v> [; PM_CTOR <t> <vs>]
#xtranslate PM_TAG <!v!> => <v>
#xtranslate PM_TAG <!v!>( [<fields,...>] ) => <v>

#xcommand PM_CTOR <!t!> <!v!> => PM_CTOR <t> <v>()
#xcommand PM_CTOR <!t!> <!v!>() => ;
   #xtranslate NOVO <t> <v>() => { "tipo" => #<t> + "." + #<v> }
#xcommand PM_CTOR <!t!> <!v!>( <!f!> [, <!fs!>] ) => ;
   PM_FIELDS <f> [, <fs>] ; ;
   #xcommand PM_BIND <t> <v> \<!PM_SOURCE!> ( \<! <f> !> [, \<! <fs> !>] ) => ;
      PM_ALIASES \<PM_SOURCE> : \< <f> \> #<f> [, \< <fs> \> #<fs>] ; ;
   #xtranslate NOVO <t> <v>( \< <f> \> [, \< <fs> \>] ) => ;
      { "tipo" => #<t> + "." + #<v>, #<f> => \< <f> \> [, #<fs> => \< <fs> \>] }

#xcommand RECORD <!t!>( <!f!> [, <!fs!>] ) => ;
   PM_FRESH <t> ; #xcommand PM_FRESH <t> => #error tipo duplicado <t> ; ;
   PM_FIELDS <f> [, <fs>] ; ;
   #xtranslate NOVO <t>( \< <f> \> [, \< <fs> \>] ) => ;
      { "tipo" => #<t>, #<f> => \< <f> \> [, #<fs> => \< <fs> \>] }

#xcommand PM_FIELDS <!f!> [, <!fs!>] => ;
   PM_FIELD <f> [; PM_FIELD <fs>] ; ;
   PM_CLEAR <f> [; PM_CLEAR <fs>]
#xcommand PM_FIELD <!f!> => #xcommand PM_FIELD <f> => #error campo repetido <f>
#xcommand PM_FIELD tipo => #error campo reservado tipo
#xcommand PM_CLEAR <!f!> => #xuncommand PM_FIELD <f> =>
#endif
