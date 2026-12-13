#include "emit.ch"
#xcommand REGISTRE <x> [ COM <suffix> ] => HB_EMIT( <x> [, <suffix>] )
#xcommand REGISTRE INICIO => OutStd( "REGISTRE", hb_eol() )
