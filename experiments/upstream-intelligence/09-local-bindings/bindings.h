#ifndef UP09_BINDINGS_H
#define UP09_BINDINGS_H

#include "hbcomp.h"

void up09_variable_add( HB_COMP_DECL, const char *, PHB_VARTYPE, unsigned long );
PHB_EXPR up09_occurrence( HB_COMP_DECL, PHB_EXPR, unsigned long );
void up09_expr_end( PHB_EXPR, const char * );
void up09_assign_fold( PHB_EXPR, PHB_EXPR );
void up09_local_addint( HB_COMP_DECL, PHB_EXPR, PHB_HVAR, int, int );
void up09_push( PHB_EXPR, HB_COMP_DECL );
void up09_pop( PHB_EXPR, HB_COMP_DECL );
void up09_ref( PHB_EXPR, HB_COMP_DECL );

#endif
