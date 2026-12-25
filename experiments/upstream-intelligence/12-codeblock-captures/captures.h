#ifndef UP12_CAPTURES_H
#define UP12_CAPTURES_H

#include "observer.h"

PHB_EXPR up12_block( PHB_EXPR, unsigned long );
PHB_EXPR up12_parameter( HB_COMP_DECL, PHB_EXPR, const char *, HB_BYTE, unsigned long );
void up12_start( HB_COMP_DECL, PHB_EXPR, int );
void up12_materialize( HB_COMP_DECL, PHB_CBVAR );
void up12_end_parameters( PHB_CBVAR );

#endif
