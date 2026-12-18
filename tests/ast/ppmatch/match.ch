#ifndef DEMO_MATCH_CH
#define DEMO_MATCH_CH
#define PM_STACK PM_EMPTY

// Fallback wire names. More specific rules can be installed by storage.ch.
#xtranslate PM_WIRE( <name> ) => <name>
#xtranslate PM_WIRE( <owner>, <name> ) => <name>
#xtranslate PM_WIRE( <owner>, <variant>, <name> ) => <name>

// Register the canonical tags once, then instantiate them per MATCH.
#xcommand UNION <!t!> = <!v!> [, <!vs!>] => PM_DECL <t> = <v> [, <vs>]
#xcommand PM_DECL <!t!> = <!v!> [, <!vs!>] => ;
   PM_FRESH <t> ; #xcommand PM_FRESH <t> => #error tipo duplicado <t> ; ;
   PM_VARIANT <t> <v> [; PM_VARIANT <t> <vs>] ; ;
   #xcommand PM_VARIANTS <t> => PM_LIST <t> : <v> [, <vs>]
#xcommand PM_FRESH <!t!> =>
#xcommand PM_VARIANT <!t!> <!v!> => #xcommand PM_VARIANT <t> <v> => #error variante repetida <v> em <t>
#xcommand PM_VARIANTS <!t!> => #error union desconhecida <t>
#xcommand MATCH <!r!> AS <!t!> => ; PM_OPEN <r>, <t>, PM_STACK
#xcommand PM_OPEN <!r!>, <!t!>, <rest,...> => ;
   PM_FREE <r> ; #xcommand PM_FREE <r> => #error match ativo para <r> ; ;
   #undef PM_STACK ; #define PM_STACK <r>, <rest> ; PM_VARIANTS <t> ; DO CASE
#xcommand PM_FREE <!r!> =>
#xcommand PM_LIST <!t!> : <!v!> [, <!vs!>] => ; PM_SET <t> PM_STACK : <v> [, <vs>]
#xcommand PM_SET <!t!> <!r!>, <rest,...> : <!v!> [, <!vs!>] => ;
   #xcommand PM_NAME #<r> => PM_REJECT <r> ; ;
   #xtranslate PM_TYPE ( <r> ) => <t> ; ;
   #xcommand PM_ALL <r> => PM_CHECK <r> : <v> [, <vs>] ; ;
   PM_ADD <t> <r> <v> [; PM_ADD <t> <r> <vs>]
#xcommand PM_ADD <!t!> <!r!> <!v!> => ;
   #xcommand PM_ARM <r> <v> => PM_EMIT <r> PM_WIRE( #<t> ), PM_WIRE( #<t>, #<v> ) ; ;
   #xcommand PM_MISSING <r> <v> => #error falta <v> em <r>
#xcommand PM_EMIT <!r!> <t>, <tag> => CASE <r>\[ "tipo" \] == <t> + "." + <tag>
#xcommand PM_ARM <!r!> <!v!> => #error ramo desconhecido ou repetido <v> em <r>
#xcommand PM_MISSING <!r!> <!v!> =>

#xcommand RAMO <!v!> => ; PM_USE <v>, PM_STACK
#xcommand PM_USE <!v!>, PM_EMPTY => #error RAMO sem MATCH
#xcommand PM_USE <!v!>, <!r!>, <rest,...> => ;
   PM_LEAVE <r> ; PM_ARM <r> <v> ; #xuncommand PM_ARM <r> <v> => ; ;
   #xuncommand PM_MISSING <r> <v> =>

// Freeze the next header before an outer alias can expand its names.
// Keep both separators: the second precedes the generated directive.
#xtranslate RAMO <!v!>( <!a!> [, <!as!>] ) => ;
   ; ; #xcommand PM_DEFER \<!t!> \<!obj!> => PM_BIND \<t> <v> \<obj> ( <a> [, <as>] ) ; ;
   PM_PATTERN <v> : #<a> [, #<as>]
#xcommand PM_PATTERN <!v!> : <names,...> => PM_NAMES <names> ; ; PM_SELECT <v>, PM_STACK
#xcommand PM_NAMES <a> [, <b>] => PM_NAME <a> [; PM_NAME <b>] ; PM_DROP <a> [; PM_DROP <b>]
#xcommand PM_NAME <a> => #xcommand PM_NAME <a> => #error nome repetido <a>
#xcommand PM_REJECT <!r!> => ;
   #xuncommand PM_DEFER \<!t!> \<!obj!> => \<t> \<obj> ; #error nome de receptor ativo <r>
#xcommand PM_DROP <a> => #xuncommand PM_NAME <a> =>
#xcommand PM_SELECT <!v!>, PM_EMPTY => #error RAMO sem MATCH
// Deletion must reproduce the two result markers used in PM_DEFER.
#xcommand PM_SELECT <!v!>, <!r!>, <rest,...> => ;
   PM_USE <v>, <r>, <rest> ; PM_DEFER PM_TYPE( <r> ) <r> ; #xuncommand PM_DEFER \<!t!> \<!obj!> => \<t> \<obj>
#xcommand PM_BIND <!t!> <!v!> <!r!> ( <args,...> ) => #error assinatura incorreta <v>
#xcommand PM_LEAVE <!r!> =>
#xtranslate PM_GET( <!r!>, <k> ) => <r>\[ <k> \]
#ifdef PM_EXPLICIT_FIELDS
#xcommand PM_ALIASES <!r!> : <!a!> <k> [, <!as!> <ks>] => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> [, <as>] ; ;
   #xtranslate CAMPO( <a> ) => PM_GET( <r>, <k> ) [; #xtranslate CAMPO( <as> ) => PM_GET( <r>, <ks> )]
// Separate one-field case: <r> would repeat the optional group once.
#xcommand PM_ALIASES <!r!> : <!a!> <k> => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> ; ;
   #xtranslate CAMPO( <a> ) => PM_GET( <r>, <k> )
#xcommand PM_REMOVE <!r!> : <!a!> [, <!as!>] => ;
   #xuncommand PM_LEAVE <r> => ; #xuntranslate CAMPO( <a> ) => [; #xuntranslate CAMPO( <as> ) =>]
#else
#xcommand PM_ALIASES <!r!> : <!a!> <k> [, <!as!> <ks>] => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> [, <as>] ; ;
   #xtranslate <a> => PM_GET( <r>, <k> ) [; #xtranslate <as> => PM_GET( <r>, <ks> )]
// Separate one-field case: <r> would repeat the optional group once.
#xcommand PM_ALIASES <!r!> : <!a!> <k> => ;
   #xcommand PM_LEAVE <r> => PM_REMOVE <r> : <a> ; ;
   #xtranslate <a> => PM_GET( <r>, <k> )
#xcommand PM_REMOVE <!r!> : <!a!> [, <!as!>] => ;
   #xuncommand PM_LEAVE <r> => ; #xuntranslate <a> => [; #xuntranslate <as> =>]
#endif

#xcommand END MATCH => ; PM_CLOSE PM_STACK
#xcommand PM_CLOSE PM_EMPTY => #error END MATCH sem MATCH
#xcommand PM_CLOSE <!r!>, <rest,...> => ;
   PM_LEAVE <r> ; #xuncommand PM_NAME #<r> => ; #xuntranslate PM_TYPE ( <r> ) => ; ;
   PM_ALL <r> ; #xuncommand PM_ALL <r> => ; #xuncommand PM_FREE <r> => ; ;
   #undef PM_STACK ; #define PM_STACK <rest> ; ENDCASE
#xcommand PM_CHECK <!r!> : <!v!> [, <!vs!>] => PM_MISSING <r> <v> [; PM_MISSING <r> <vs>]
#xcommand VERIFICAR MATCHES => ; PM_FINISHED PM_STACK
#xcommand PM_FINISHED PM_EMPTY =>
#xcommand PM_FINISHED <!r!>, <rest,...> => #error falta END MATCH em <r>
#endif
