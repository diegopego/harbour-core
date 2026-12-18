#ifndef DEMO_STORAGE_CH
#define DEMO_STORAGE_CH
#include "registro.ch"

// Put mappings after declarations and before CONTEM or any constructor.
// The final identifier is data. Its spelling is preserved by stringification.
#xcommand STORAGE <!t!> AS <!id!> => ;
   PM_SLOT <t> AS <id> ; ; #xtranslate PM_WIRE( #<t> ) => #<id>
#xcommand STORAGE <!t!> <!f!> AS <!id!> => ;
   PM_SLOT <t> <f> AS <id> ; ; #xtranslate PM_WIRE( #<t>, #<f> ) => #<id>
#xcommand STORAGE <!t!> <!v!> <!f!> AS <!id!> => ;
   PM_SLOT <t> <v> <f> AS <id> ; ; #xtranslate PM_WIRE( #<t>, #<v>, #<f> ) => #<id>

#xcommand PM_SLOT <!t!> AS <!id!> => PM_UNIQUE_TYPE <id> ; ;
   #xcommand PM_UNIQUE_TYPE <id> => #error duplicate storage type <id> ; ;
   #xcommand PM_SLOT <t> AS \<!other!> => #error duplicate storage mapping <t>
#xcommand PM_SLOT <!t!> <!f!> AS <!id!> => PM_UNIQUE_MEMBER <t> <id> ; ;
   #xcommand PM_UNIQUE_MEMBER <t> <id> => #error duplicate storage member <id> ; ;
   #xcommand PM_SLOT <t> <f> AS \<!other!> => #error duplicate storage mapping <t> <f>
#xcommand PM_SLOT <!t!> <!v!> <!f!> AS <!id!> => PM_UNIQUE_FIELD <t> <v> <id> ; ;
   #xcommand PM_UNIQUE_FIELD <t> <v> <id> => #error duplicate storage field <id> ; ;
   #xcommand PM_SLOT <t> <v> <f> AS \<!other!> => #error duplicate storage mapping <t> <v> <f>
#xcommand PM_UNIQUE_TYPE <!id!> =>
#xcommand PM_UNIQUE_MEMBER <!t!> <!id!> =>
#xcommand PM_UNIQUE_FIELD <!t!> <!v!> <!id!> =>
#xcommand PM_UNIQUE_MEMBER <!t!> tipo => #error reserved storage key tipo
#xcommand PM_UNIQUE_FIELD <!t!> <!v!> tipo => #error reserved storage key tipo
#endif
