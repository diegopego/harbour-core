/*
 * Harbour 3.2.1dev (r2612110204)
 * GNU C 13.3 (64-bit)
 * Generated C source from "/tmp/harbour-spike01/kit/plus.prg"
 */

#include "hbvmpub.h"
#include "hbpcode.h"
#include "hbinit.h"
#include "hbxvm.h"


HB_FUNC( MAIN );
HB_FUNC_EXTERN( __MVPRIVATE );
HB_FUNC_EXTERN( QOUT );
HB_FUNC_STATIC( ADDVALUES );
HB_FUNC_EXTERN( ERRORLEVEL );


HB_INIT_SYMBOLS_BEGIN( hb_vm_SymbolInit_PLUS_REAL )
{ "MAIN", {HB_FS_PUBLIC | HB_FS_FIRST | HB_FS_LOCAL}, {HB_FUNCNAME( MAIN )}, NULL },
{ "PX", {HB_FS_PUBLIC | HB_FS_MEMVAR}, {NULL}, NULL },
{ "PY", {HB_FS_PUBLIC | HB_FS_MEMVAR}, {NULL}, NULL },
{ "__MVPRIVATE", {HB_FS_PUBLIC}, {HB_FUNCNAME( __MVPRIVATE )}, NULL },
{ "QOUT", {HB_FS_PUBLIC}, {HB_FUNCNAME( QOUT )}, NULL },
{ "ADDVALUES", {HB_FS_STATIC | HB_FS_LOCAL}, {HB_FUNCNAME( ADDVALUES )}, NULL },
{ "ERRORLEVEL", {HB_FS_PUBLIC}, {HB_FUNCNAME( ERRORLEVEL )}, NULL }
HB_INIT_SYMBOLS_EX_END( hb_vm_SymbolInit_PLUS_REAL, "/tmp/harbour-spike01/kit/plus.prg", 0x0, 0x0003 )

#if defined( HB_PRAGMA_STARTUP )
   #pragma startup hb_vm_SymbolInit_PLUS_REAL
#elif defined( HB_DATASEG_STARTUP )
   #define HB_DATASEG_BODY    HB_DATASEG_FUNC( hb_vm_SymbolInit_PLUS_REAL )
   #include "hbiniseg.h"
#endif

HB_FUNC( MAIN )
{
   HB_BOOL fValue;
   do {
	hb_xvmFrame( 2, 0 );
	hb_xvmSetLine( 2 );
	hb_xvmLocalSetInt( 1, 40L );
	hb_xvmSetLine( 3 );
	hb_xvmLocalSetInt( 2, 2L );
	hb_xvmSetLine( 4 );
	hb_xvmPushLocal( 1 );
	hb_xvmPushLocal( 2 );
	hb_xvmPushFuncSymbol( symbols + 3 );
	hb_xvmPushSymbol( symbols + 1 );
	hb_xvmPushSymbol( symbols + 2 );
	if( hb_xvmDo( 2 ) ) break;
	if( hb_xvmPopMemvar( symbols + 2 ) ) break;
	if( hb_xvmPopMemvar( symbols + 1 ) ) break;
	hb_xvmSetLine( 5 );
	hb_xvmPushFuncSymbol( symbols + 4 );
	hb_xvmPushStringConst( "ADD", 3 );
	hb_xvmPushFuncSymbol( symbols + 5 );
	hb_xvmPushLocal( 1 );
	hb_xvmPushLocal( 2 );
	if( hb_xvmFunction( 2 ) ) break;
	hb_xvmPushInteger( 42 );
	hb_xvmPushInteger( 3 );
	hb_xvmPushStringConst( "px + py", 7 );
	if( hb_xvmMacroPushList( 11 ) ) break;
	if( hb_xvmMacroDo( 2 ) ) break;
	hb_xvmSetLine( 6 );
	hb_xvmPushFuncSymbol( symbols + 5 );
	hb_xvmPushLocal( 1 );
	hb_xvmPushLocal( 2 );
	if( hb_xvmFunction( 2 ) ) break;
	if( hb_xvmNotEqualIntIs( 42L, &fValue ) ) break;
	if( fValue )
		goto lab00001;
	hb_xvmPushStringConst( "px + py", 7 );
	if( hb_xvmMacroPush( 11 ) ) break;
	if( hb_xvmNotEqualIntIs( 42L, &fValue ) ) break;
	if( !fValue )
		goto lab00002;
lab00001: ;
	hb_xvmSetLine( 7 );
	hb_xvmPushFuncSymbol( symbols + 6 );
	hb_xvmPushInteger( 1 );
	if( hb_xvmDo( 1 ) ) break;
lab00002: ;
	hb_xvmSetLine( 9 );
	/* *** END PROC *** */
   } while( 0 );
}

HB_FUNC_STATIC( ADDVALUES )
{
   do {
	hb_xvmFrame( 0, 2 );
	hb_xvmSetLine( 12 );
	hb_xvmPushLocal( 1 );
	hb_xvmPushLocal( 2 );
	if( hb_xvmPlus() ) break;
	hb_xvmRetValue();
	/* *** END PROC *** */
   } while( 0 );
}
