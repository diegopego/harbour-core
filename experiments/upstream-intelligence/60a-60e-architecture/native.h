#ifndef HBCI8B_NATIVE_H
#define HBCI8B_NATIVE_H
#include <stdio.h>

/* ABI 1. Events contain scalar values and a copied name. The event pointer is
 * borrowed for the duration of the callback. Consumers own their own state.
 * Offsets are phase-relative. No compiler pointers cross this boundary. */
#define HBCI8B_ABI 1

typedef struct
{
   char kind;
   unsigned long offset;
   long a, b;
   char name[ HB_SYMBOL_NAME_LEN + 1 ];
} HBCI8B_EVENT;

typedef void ( * HBCI8B_CONSUMER )( const HBCI8B_EVENT *, void * );

struct hbci8b
{
   unsigned long before, final, instructions;
   FILE * facts;
   int failed;
};

void hbci8b_before( HB_COMP_DECL );
void hbci8b_export( HB_COMP_DECL );

#endif
