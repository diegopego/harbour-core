#ifndef UP14_MESSAGES_H
#define UP14_MESSAGES_H

#include "hbcomp.h"

PHB_EXPR up14_site( PHB_EXPR expr, unsigned long first, unsigned long last );
PHB_EXPR up14_send( HB_COMP_DECL, PHB_EXPR expr, unsigned long sequence, const char * source );
PHB_EXPR up14_receiver( PHB_EXPR expr, unsigned long first, unsigned long last );
PHB_EXPR up14_call_result( HB_COMP_DECL, PHB_EXPR expr );
void up14_eval( HB_COMP_DECL, PHB_EXPR expr );
void up14_forget( PHB_EXPR expr );
void up14_copy( PHB_EXPR target, PHB_EXPR source );
void up14_assignment( HB_COMP_DECL, PHB_EXPR expr );
void up14_message( HB_COMP_DECL, PHB_EXPR expr, HB_BOOL object, HB_BOOL setter );
HB_BYTE up14_operation( HB_COMP_DECL, PHB_EXPR expr, const char * role,
                        const char * name, HB_BYTE opcode, int count );

#endif
