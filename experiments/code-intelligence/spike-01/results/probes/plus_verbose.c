/*
 * Harbour 3.2.1dev (r2612110204)
 * GNU C 13.3 (64-bit)
 * Generated C source from "/tmp/harbour-spike01/kit/plus.prg"
 */

#include "hbvmpub.h"
#include "hbpcode.h"
#include "hbinit.h"


HB_FUNC( MAIN );
HB_FUNC_EXTERN( __MVPRIVATE );
HB_FUNC_EXTERN( QOUT );
HB_FUNC_STATIC( ADDVALUES );
HB_FUNC_EXTERN( ERRORLEVEL );


HB_INIT_SYMBOLS_BEGIN( hb_vm_SymbolInit_PLUS_VERBOSE )
{ "MAIN", {HB_FS_PUBLIC | HB_FS_FIRST | HB_FS_LOCAL}, {HB_FUNCNAME( MAIN )}, NULL },
{ "PX", {HB_FS_PUBLIC | HB_FS_MEMVAR}, {NULL}, NULL },
{ "PY", {HB_FS_PUBLIC | HB_FS_MEMVAR}, {NULL}, NULL },
{ "__MVPRIVATE", {HB_FS_PUBLIC}, {HB_FUNCNAME( __MVPRIVATE )}, NULL },
{ "QOUT", {HB_FS_PUBLIC}, {HB_FUNCNAME( QOUT )}, NULL },
{ "ADDVALUES", {HB_FS_STATIC | HB_FS_LOCAL}, {HB_FUNCNAME( ADDVALUES )}, NULL },
{ "ERRORLEVEL", {HB_FS_PUBLIC}, {HB_FUNCNAME( ERRORLEVEL )}, NULL }
HB_INIT_SYMBOLS_EX_END( hb_vm_SymbolInit_PLUS_VERBOSE, "/tmp/harbour-spike01/kit/plus.prg", 0x0, 0x0003 )

#if defined( HB_PRAGMA_STARTUP )
   #pragma startup hb_vm_SymbolInit_PLUS_VERBOSE
#elif defined( HB_DATASEG_STARTUP )
   #define HB_DATASEG_BODY    HB_DATASEG_FUNC( hb_vm_SymbolInit_PLUS_VERBOSE )
   #include "hbiniseg.h"
#endif

HB_FUNC( MAIN )
{
   static const HB_BYTE pcode[] =
   {
	HB_P_FRAME, 2, 0,	/* locals, params */
/* 00003 */ HB_P_LINE, 2, 0,	/* 2 */
	HB_P_PUSHBYTE, 40,	/* 40 */
	HB_P_POPLOCALNEAR, 1,	/* X */
/* 00010 */ HB_P_LINE, 3, 0,	/* 3 */
	HB_P_PUSHBYTE, 2,	/* 2 */
	HB_P_POPLOCALNEAR, 2,	/* Y */
/* 00017 */ HB_P_LINE, 4, 0,	/* 4 */
	HB_P_PUSHLOCALNEAR, 1,	/* X */
	HB_P_PUSHLOCALNEAR, 2,	/* Y */
	HB_P_PUSHFUNCSYM, 3, 0,	/* __MVPRIVATE */
	HB_P_PUSHSYMNEAR, 1,	/* PX */
	HB_P_PUSHSYMNEAR, 2,	/* PY */
	HB_P_DOSHORT, 2,
	HB_P_POPMEMVAR, 2, 0,	/* PY */
	HB_P_POPMEMVAR, 1, 0,	/* PX */
/* 00039 */ HB_P_LINE, 5, 0,	/* 5 */
	HB_P_PUSHFUNCSYM, 4, 0,	/* QOUT */
	HB_P_PUSHSTRSHORT, 4,	/* 4 */
	'A', 'D', 'D', 0,
	HB_P_PUSHFUNCSYM, 5, 0,	/* ADDVALUES */
	HB_P_PUSHLOCALNEAR, 1,	/* X */
	HB_P_PUSHLOCALNEAR, 2,	/* Y */
	HB_P_FUNCTIONSHORT, 2,
	HB_P_PUSHBYTE, 42,	/* 42 */
	HB_P_PUSHBYTE, 3,	/* 3 */
	HB_P_PUSHSTRSHORT, 8,	/* 8 */
	'p', 'x', ' ', '+', ' ', 'p', 'y', 0,
	HB_P_MACROPUSHLIST, 11,
	HB_P_MACRODO, 2, 0,
/* 00079 */ HB_P_LINE, 6, 0,	/* 6 */
	HB_P_PUSHFUNCSYM, 5, 0,	/* ADDVALUES */
	HB_P_PUSHLOCALNEAR, 1,	/* X */
	HB_P_PUSHLOCALNEAR, 2,	/* Y */
	HB_P_FUNCTIONSHORT, 2,
	HB_P_PUSHBYTE, 42,	/* 42 */
	HB_P_NOTEQUAL,
	HB_P_JUMPTRUENEAR, 19,	/* 19 (abs: 00113) */
	HB_P_PUSHSTRSHORT, 8,	/* 8 */
	'p', 'x', ' ', '+', ' ', 'p', 'y', 0,
	HB_P_MACROPUSH, 11,
	HB_P_PUSHBYTE, 42,	/* 42 */
	HB_P_NOTEQUAL,
	HB_P_JUMPFALSENEAR, 11,	/* 11 (abs: 00122) */
/* 00113 */ HB_P_LINE, 7, 0,	/* 7 */
	HB_P_PUSHFUNCSYM, 6, 0,	/* ERRORLEVEL */
	HB_P_ONE,
	HB_P_DOSHORT, 1,
/* 00122 */ HB_P_LINE, 9, 0,	/* 9 */
	HB_P_ENDPROC
/* 00126 */
   };

   hb_vmExecute( pcode, symbols );
}

HB_FUNC_STATIC( ADDVALUES )
{
   static const HB_BYTE pcode[] =
   {
	HB_P_FRAME, 0, 2,	/* locals, params */
/* 00003 */ HB_P_LINE, 12, 0,	/* 12 */
	HB_P_PUSHLOCALNEAR, 1,	/* X */
	HB_P_PUSHLOCALNEAR, 2,	/* Y */
	HB_P_PLUS,
	HB_P_RETVALUE,
	HB_P_ENDPROC
/* 00013 */
   };

   hb_vmExecute( pcode, symbols );
}
