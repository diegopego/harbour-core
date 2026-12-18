#ifndef DEMO_REGISTRO_CH
#define DEMO_REGISTRO_CH
#include "match.ch"

// Extract the variant list separately from the constructor signatures.
#xcommand UNION <!t!> = <v> [, <vs>] => ;
  ; #xcommand PM_KNOWN <t> => ; ;
   PM_DECL <t> = PM_TAG <v> [, PM_TAG <vs>] ; ;
   PM_CTOR <t> <v> [; PM_CTOR <t> <vs>]
#xtranslate PM_TAG <!v!> => <v>
#xtranslate PM_TAG <!v!>( [<fields,...>] ) => <v>

#xcommand PM_CTOR <!t!> <!v!> => PM_CTOR <t> <v>()
#xcommand PM_CTOR <!t!> <!v!>() => ;
   #xtranslate NOVO <t> <v>() => { "tipo" => PM_WIRE( #<t> ) + "." + PM_WIRE( #<t>, #<v> ) }
#xcommand PM_CTOR <!t!> <!v!>( <!f!> [, <!fs!>] ) => ;
   PM_FIELDS <f> [, <fs>] ; ;
   PM_SIGNATURE <t> <v> ( <f> [, <fs>] ) ; ;
   #xcommand PM_BIND <t> <v> \<!PM_SOURCE!> ( \<! <f> !> [, \<! <fs> !>] ) => ;
      PM_ALIASES \<PM_SOURCE> : \< <f> \> PM_WIRE( #<t>, #<v>, #<f> ) [, \< <fs> \> PM_WIRE( #<t>, #<v>, #<fs> )] ; ;
   #xtranslate NOVO <t> <v>( \< <f> \> [, \< <fs> \>] ) => ;
      { "tipo" => PM_WIRE( #<t> ) + "." + PM_WIRE( #<t>, #<v> ), PM_WIRE( #<t>, #<v>, #<f> ) => \< <f> \> [, PM_WIRE( #<t>, #<v>, #<fs> ) => \< <fs> \>] }
// Avoid repeating the owner in an empty optional field group.
#xcommand PM_CTOR <!t!> <!v!>( <!f!> ) => ;
   PM_FIELDS <f> ; ;
   PM_SIGNATURE <t> <v> ( <f> ) ; ;
   #xcommand PM_BIND <t> <v> \<!PM_SOURCE!> ( \<! <f> !> ) => ;
      PM_ALIASES \<PM_SOURCE> : \< <f> \> PM_WIRE( #<t>, #<v>, #<f> ) ; ;
   #xtranslate NOVO <t> <v>( \< <f> \> ) => ;
      { "tipo" => PM_WIRE( #<t> ) + "." + PM_WIRE( #<t>, #<v> ), PM_WIRE( #<t>, #<v>, #<f> ) => \< <f> \> }

#xcommand RECORD <!t!>( <!f!> [, <!fs!>] ) => ;
   PM_FRESH <t> ; #xcommand PM_FRESH <t> => #error tipo duplicado <t> ; ;
   PM_FIELDS <f> [, <fs>] ; ;
   #xcommand PM_KNOWN <t> => ; ;
   #xcommand PM_RECORD <t> ( <f> [, <fs>] ) \<!obj!> \<key> => ;
      PM_PROJECT #<t> , \<obj> \<key> : <f> [, <fs>] ; ;
   #xtranslate NOVO <t>( \< <f> \> [, \< <fs> \>] ) => ;
      { "tipo" => PM_WIRE( #<t> ), PM_WIRE( #<t>, #<f> ) => \< <f> \> [, PM_WIRE( #<t>, #<fs> ) => \< <fs> \>] }
// Avoid repeating the owner in an empty optional field group.
#xcommand RECORD <!t!>( <!f!> ) => ;
   PM_FRESH <t> ; #xcommand PM_FRESH <t> => #error tipo duplicado <t> ; ;
   PM_FIELDS <f> ; ;
   #xcommand PM_KNOWN <t> => ; ;
   #xcommand PM_RECORD <t> ( <f> ) \<!obj!> \<key> => ;
      PM_PROJECT #<t> , \<obj> \<key> : <f> ; ;
   #xtranslate NOVO <t>( \< <f> \> ) => ;
      { "tipo" => PM_WIRE( #<t> ), PM_WIRE( #<t>, #<f> ) => \< <f> \> }

#xcommand PM_FIELDS <!f!> [, <!fs!>] => ;
   PM_FIELD <f> [; PM_FIELD <fs>] ; ;
   PM_CLEAR <f> [; PM_CLEAR <fs>]
#xcommand PM_FIELD <!f!> => #xcommand PM_FIELD <f> => #error campo repetido <f>
#xcommand PM_FIELD tipo => #error campo reservado tipo
#xcommand PM_CLEAR <!f!> => #xuncommand PM_FIELD <f> =>

#xcommand PM_SIGNATURE <!t!> <!v!> ( <args,...> ) =>
#xcommand PM_SIGNATURE <!t!> <!v!> ( <!f!> ) => ;
   #xcommand PM_UNARY <t> <v> ( <f> ) \<!inner!> => PM_LINK <t> <v> PM_WIRE( #<t>, #<v>, #<f> ) \<inner>
#endif
