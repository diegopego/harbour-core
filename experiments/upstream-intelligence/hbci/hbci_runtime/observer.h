#ifndef UP17_OBSERVER_H
#define UP17_OBSERVER_H

#include "hbcomp.h"
#include "hbpp.h"

typedef struct
{
   unsigned long first, last;
   int type_token;
} UP17_LOCATION;

#define YYLLOC_DEFAULT( current, rhs, count ) \
   do { \
      ( current ).first = ( count ) ? YYRHSLOC( rhs, 1 ).first : 0; \
      ( current ).last = ( count ) ? YYRHSLOC( rhs, count ).last : 0; \
      ( current ).type_token = ( count ) ? YYRHSLOC( rhs, 1 ).type_token : 0; \
   } while( 0 )

void hbci_send( PHB_EXPR send );
void hbci_member( HB_COMP_DECL, unsigned long token );
void hbci_match( unsigned long expansion, PHB_PP_TOKEN first, PHB_PP_TOKEN end );
void hbci_step( PHB_EXPR expr, const char * phase, PHB_EXPR related );
PHB_EXPR hbci_node( HB_COMP_DECL, PHB_EXPR expr, unsigned long site );
PHB_EXPR hbci_binary( HB_COMP_DECL, PHB_EXPR expr, unsigned long site, unsigned long left, unsigned long right );
void hbci_return( HB_COMP_DECL, PHB_EXPR expr, unsigned long site, unsigned long keyword );
void hbci_formal( PHB_HFUNC function, PHB_HVAR var );
void hbci_dispatch( PHB_EXPR call, unsigned long count, HB_BOOL macro, const char * role );
void hbci_arguments_end( PHB_EXPR call );
void hbci_push( PHB_EXPR list, PHB_EXPR expr, unsigned long ordinal );
void hbci_token( int code, unsigned long site, int identifier, int macro );
int hbci_preview( void );
void hbci_callee( HB_COMP_DECL, unsigned long site );
void hbci_output( unsigned long event, unsigned long input, unsigned long literal, const char * value );
void hbci_name( unsigned long site );
void up17_start( void );
void up17_module( const char * path );
void up17_finish( int status );
HB_BOOL up17_enabled( void );
void up17_event( const char * format, ... );
const char * up17_hex( const char * text );
FILE * up17_open( const char * path, const char * mode, FILE * parent, int line );
void up17_file( FILE * file, const char * path, FILE * parent, int line );
void up17_close( FILE * file );
void up17_site( PHB_PP_TOKEN token, FILE * file, long offset, const char * bytes, HB_SIZE len );
unsigned long up26_rule( const void * rule, PHB_PP_TOKEN match, const char * kind, const char * action );
void up26_rule_end( const void * rule, const char * action, PHB_PP_TOKEN site );
unsigned long up26_expand( const void * rule, PHB_PP_TOKEN match, const char * kind,
                           unsigned long trigger, int exact, int line );
void up26_pp_preview( unsigned long expansion, const char * kind, unsigned int marker,
                      unsigned int partition, const char * value );
void up26_pp_clone( PHB_PP_TOKEN result, PHB_PP_TOKEN source );
unsigned long up18_pp_origin( PHB_PP_TOKEN token );
void up18_pp_step( PHB_PP_TOKEN token, const char * kind, unsigned long left, unsigned long right, unsigned long expansion );
void up17_token_end( PHB_PP_TOKEN token );
unsigned long up17_token( PHB_PP_TOKEN token, const char * name );
void up18_variable( HB_COMP_DECL, const char * name, PHB_VARTYPE type, unsigned long site );
void up18_typed_variable( HB_COMP_DECL, const char *, PHB_VARTYPE, unsigned long, UP17_LOCATION );
void up18_dimension( HB_COMP_DECL, const char *, PHB_VARTYPE, unsigned long, PHB_VARTYPE, UP17_LOCATION );
void up18_insert( PHB_HFUNC owner, PHB_HVAR var, unsigned long site, int slot, int scope );
void up17_owner_end( PHB_HFUNC owner );
void up17_var_end( PHB_HVAR var );
PHB_EXPR up17_expr( HB_COMP_DECL, PHB_EXPR expr, unsigned long site );
PHB_EXPR up18_mark( PHB_EXPR expr, char role );
void up18_push_ref( PHB_EXPR expr, HB_COMP_DECL );
void up17_expr_end( PHB_EXPR expr );
void up17_resolved( HB_COMP_DECL, PHB_EXPR expr, PHB_HVAR var, int slot, int scope, char access );
void up17_push( PHB_EXPR expr, HB_COMP_DECL );
void up17_pop( PHB_EXPR expr, HB_COMP_DECL );

void up18_function( HB_COMP_DECL, const char *, HB_SYMBOLSCOPE, int, unsigned long );
void up18_owner( PHB_HFUNC, unsigned long, PHB_HFUNC, const char * );
PHB_EXPR up18_block( PHB_EXPR, unsigned long );
void up18_block_syntax_end( PHB_EXPR );
void up18_block_start( HB_COMP_DECL, PHB_EXPR, int );
PHB_EXPR up18_parameter( HB_COMP_DECL, PHB_EXPR, const char *, HB_BYTE, unsigned long );
unsigned long up18_parameter_site( PHB_CBVAR );
void up18_materialize( HB_COMP_DECL, PHB_CBVAR );
void up18_parameters_end( PHB_CBVAR );
void up18_capture( PHB_HFUNC, PHB_HVAR, PHB_HVAR, int );
void up18_capture_slot( PHB_HVAR, int );
void up18_capture_end( PHB_HVAR );
PHB_HVAR up18_find_expr( HB_COMP_DECL, PHB_EXPR, int *, int *, char );
void up18_rewrite( PHB_EXPR, PHB_EXPR );
PHB_EXPR up18_call( HB_COMP_DECL, PHB_EXPR, unsigned long );
void up18_funref( PHB_EXPR, PHB_EXPR );
void up18_push_call( HB_COMP_DECL, PHB_EXPR );
void up18_push_funref( HB_COMP_DECL, PHB_EXPR );
void up18_selected( HB_COMP_DECL, PHB_EXPR, PHB_HSYMBOL, HB_USHORT );
void up18_pcode_noops( PHB_HFUNC, const HB_SIZE *, HB_SIZE );
void up18_pcode_shift( PHB_HFUNC, HB_SIZE, HB_SIZE, HB_SIZE );
void up46_pcode_embed( PHB_HFUNC, PHB_HFUNC );
void up18_pcode_end( PHB_HFUNC );
void up18_symbols_end( void );

void up19_emit_symbol( PHB_HSYMBOL, unsigned int );
void up19_message( HB_COMP_DECL, const char *, HB_USHORT, HB_BOOL );
PHB_EXPR up19_site( HB_COMP_DECL, PHB_EXPR, unsigned long );
void up19_message_expr( HB_COMP_DECL, PHB_EXPR, const char *, HB_BOOL, HB_BOOL );
void up33_dynamic_decl( PHB_HFUNC, unsigned long, int, const char * );
void up34_alias_begin( PHB_EXPR );
void up34_alias_end( void );
void up34_alias_opcode( HB_COMP_DECL, HB_BYTE, const char * );
#endif
