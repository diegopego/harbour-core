#xcommand UNION <!t!> = <!v!>( <!campo!> ) [, <!vs!>( <!campos!> )] => ;
   UNION <t> = <v> [, <vs>] ; ;
   PM_CTOR <t> <v> <campo> [; PM_CTOR <t> <vs> <campos>]
#xcommand PM_CTOR <!t!> <!v!> <!campo!> => ;
   #xtranslate NOVO <t> <v>( \<x> ) => { "tipo" => #<v>, #<campo> => \<x> }
