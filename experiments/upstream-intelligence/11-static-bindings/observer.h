#ifndef UP11_OBSERVER_H
#define UP11_OBSERVER_H

#include "bindings.h"

PHB_EXPR up11_initializer( PHB_EXPR, unsigned long );
unsigned long up11_left_reference( HB_COMP_DECL, PHB_EXPR, HB_SIZE );
void up11_consume( HB_COMP_DECL, PHB_EXPR, unsigned long, HB_BYTE );

#endif
