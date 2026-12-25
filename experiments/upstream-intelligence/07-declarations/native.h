#ifndef UP07_NATIVE_H
#define UP07_NATIVE_H

#include "hbcomp.h"
#include "hbpp.h"

typedef struct
{
   unsigned long first, last;
} UP07_LOCATION;

/* Bison transports the span of the RHS. Zero denotes no PP occurrence. */
#define YYLLOC_DEFAULT( current, rhs, count ) \
   do { \
      ( current ).first = ( count ) ? YYRHSLOC( rhs, 1 ).first : 0; \
      ( current ).last = ( count ) ? YYRHSLOC( rhs, count ).last : 0; \
   } while( 0 )

PHB_PP_TOKEN up07_pp_get( PHB_PP_STATE state, unsigned long * sequence );
void up07_function( HB_COMP_DECL, const char * name, HB_SYMBOLSCOPE scope,
                    int type, unsigned long sequence );
void up07_lex( unsigned long sequence, int token, const char * name, HB_BOOL ordinary );

#endif
