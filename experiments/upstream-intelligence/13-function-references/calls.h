#ifndef UP13_CALLS_H
#define UP13_CALLS_H

#include "hbcomp.h"

PHB_EXPR up13_syntax( HB_COMP_DECL, PHB_EXPR expr, unsigned long sequence );
void up13_reference( PHB_EXPR call, PHB_EXPR ref );
void up13_push_call( HB_COMP_DECL, PHB_EXPR expr );
void up13_push_ref( HB_COMP_DECL, PHB_EXPR expr );
HB_BYTE up13_operation( HB_COMP_DECL, PHB_EXPR expr, const char * operation, HB_BYTE opcode );
void up13_reduced( PHB_EXPR expr );
void up13_end_expr( PHB_EXPR expr );

#endif
