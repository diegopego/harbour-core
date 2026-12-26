#ifndef UP17_OBSERVER_H
#define UP17_OBSERVER_H

#include "hbcomp.h"
#include "hbpp.h"

typedef struct
{
   unsigned long first, last;
} UP17_LOCATION;

#define YYLLOC_DEFAULT( current, rhs, count ) \
   do { \
      ( current ).first = ( count ) ? YYRHSLOC( rhs, 1 ).first : 0; \
      ( current ).last = ( count ) ? YYRHSLOC( rhs, count ).last : 0; \
   } while( 0 )

void up17_start( void );
void up17_module( const char * path );
void up17_finish( int status );
HB_BOOL up17_enabled( void );
void up17_event( const char * format, ... );
const char * up17_hex( const char * text );
FILE * up17_open( const char * path, const char * mode );
void up17_file( FILE * file, const char * path );
void up17_close( FILE * file );
void up17_site( PHB_PP_TOKEN token, FILE * file, long offset, const char * bytes, HB_SIZE len );
void up17_token_end( PHB_PP_TOKEN token );
unsigned long up17_token( PHB_PP_TOKEN token, const char * name );
void up17_param( HB_COMP_DECL, const char * name, PHB_VARTYPE type, unsigned long site );
void up17_insert( PHB_HFUNC owner, PHB_HVAR var, unsigned long site, int slot );
void up17_owner_end( PHB_HFUNC owner );
void up17_var_end( PHB_HVAR var );
PHB_EXPR up17_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site );
void up17_expr_end( PHB_EXPR expr );
void up17_resolved( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var, int slot, int scope, char access );
void up17_push( PHB_EXPR expr, HB_COMP_DECL );
void up17_pop( PHB_EXPR expr, HB_COMP_DECL );

#endif
