#ifndef DEMO_MATCH_CH
#define DEMO_MATCH_CH
#define PM_STACK PM_EMPTY

// Register the canonical tags once, then instantiate them per MATCH.
#xcommand UNION <!t!> = <!v!> [, <!vs!>] => ;
   PM_FRESH <t> ; #xcommand PM_FRESH <t> => #error union duplicada <t> ; ;
   #xcommand PM_VARIANTS <t> => PM_LIST <v> [, <vs>]
#xcommand PM_FRESH <!t!> =>
#xcommand PM_VARIANTS <!t!> => #error union desconhecida <t>
#xcommand MATCH <!r!> AS <!t!> => ; PM_OPEN <r>, <t>, PM_STACK
#xcommand PM_OPEN <!r!>, <!t!>, <rest,...> => ;
   PM_FREE <r> ; #xcommand PM_FREE <r> => #error match ativo para <r> ; ;
   #undef PM_STACK ; #define PM_STACK <r>, <rest> ; PM_VARIANTS <t> ; DO CASE
#xcommand PM_FREE <!r!> =>
#xcommand PM_LIST <!v!> [, <!vs!>] => ; PM_SET PM_STACK : <v> [, <vs>]
#xcommand PM_SET <!r!>, <rest,...> : <!v!> [, <!vs!>] => ;
   #xcommand PM_ALL <r> => PM_CHECK <r> : <v> [, <vs>] ; ;
   PM_ADD <r> <v> [; PM_ADD <r> <vs>]
#xcommand PM_ADD <!r!> <!v!> => ;
   PM_UNIQUE <r> <v> ; #xcommand PM_UNIQUE <r> <v> => #error variante repetida <v> ; ;
   #xcommand PM_ARM <r> <v> => PM_EMIT <r> #<v> ; ;
   #xcommand PM_MISSING <r> <v> => #error falta <v> em <r>
#xcommand PM_UNIQUE <!r!> <!v!> =>
#xcommand PM_EMIT <!r!> <tag> => CASE <r>\[ "tipo" \] == <tag>
#xcommand PM_ARM <!r!> <!v!> => #error ramo desconhecido ou repetido <v> em <r>
#xcommand PM_MISSING <!r!> <!v!> =>

#xcommand RAMO <!v!> => ; PM_USE <v>, PM_STACK
#xcommand PM_USE <!v!>, PM_EMPTY => #error RAMO sem MATCH
#xcommand PM_USE <!v!>, <!r!>, <rest,...> => ;
   PM_ARM <r> <v> ; #xuncommand PM_ARM <r> <v> => ; ;
   #xuncommand PM_MISSING <r> <v> =>

#xcommand END MATCH => ; PM_CLOSE PM_STACK
#xcommand PM_CLOSE PM_EMPTY => #error END MATCH sem MATCH
#xcommand PM_CLOSE <!r!>, <rest,...> => ;
   PM_ALL <r> ; #xuncommand PM_ALL <r> => ; #xuncommand PM_FREE <r> => ; ;
   #undef PM_STACK ; #define PM_STACK <rest> ; ENDCASE
#xcommand PM_CHECK <!r!> : <!v!> [, <!vs!>] => PM_DONE <r> <v> [; PM_DONE <r> <vs>]
#xcommand PM_DONE <!r!> <!v!> => PM_MISSING <r> <v> ; #xuncommand PM_UNIQUE <r> <v> =>
#xcommand VERIFICAR MATCHES => ; PM_FINISHED PM_STACK
#xcommand PM_FINISHED PM_EMPTY =>
#xcommand PM_FINISHED <!r!>, <rest,...> => #error falta END MATCH em <r>
#endif
