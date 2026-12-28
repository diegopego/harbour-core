PROCEDURE Main( order, mode )
   LOCAL a := hb_compileBuf( "harbour", "-n", "-q2", "file.prg" )
   LOCAL source := "FUNCTION CollisionTen()" + Chr( 10 ) + 'RETURN "B"' + Chr( 10 ) + ;
                   "FUNCTION ExistingTen()" + Chr( 10 ) + 'RETURN "B"'
   LOCAL b := hb_compileFromBuf( source, "harbour", "-n", "-q2" )
   LOCAL built := "FUNCTION C" + Upper( "ollisionTen" ) + "()" + Chr( 10 ) + 'RETURN "C"'
   LOCAL third := hb_compileFromBuf( built, "harbour", "-n", "-q2" )
   LOCAL first := iif( order == "AB", a, b ), second := iif( order == "AB", b, a )
   LOCAL one, two, err
   LOCAL old := ErrorBlock( {|e| Break( e ) } )
   IF hb_mtvm()
      ErrorLevel( 3 )
      QUIT
   ENDIF
   mode := Val( mode )
   Emit( "modules", hb_SHA256( a ), hb_SHA256( b ), hb_SHA256( third ), hb_SHA256( source ), hb_SHA256( built ) )
   StateAt( "initial" )
   BEGIN SEQUENCE
      hb_hrbLoad( "absent.hrb" )
   RECOVER USING err
      Emit( "failed", err:subCode )
   END SEQUENCE
   ErrorBlock( old )
   StateAt( "failed" )
   one := LoadOne( mode, first )
   StateAt( "one" )
   two := LoadOne( mode, second )
   StateAt( "two" )
   hb_hrbUnload( two )
   StateAt( "pop" )
   hb_hrbUnload( one )
   StateAt( "empty" )
   one := LoadOne( mode, first )
   StateAt( "repeat" )
   hb_hrbUnload( one )
   StateAt( "again" )
   one := LoadOne( mode, third )
   StateAt( "constructed" )
   hb_hrbUnload( one )
   StateAt( "end" )
   RETURN

STATIC FUNCTION LoadOne( mode, bytes )
   LOCAL handle := hb_hrbLoad( mode, bytes )
   Emit( "load", hb_SHA256( bytes ), hb_hrbGetFunList( handle ), ;
         OwnsLookup( "COLLISIONTEN", hb_hrbGetFunSym( handle, "COLLISIONTEN" ) ), hb_hrbDo( handle ) )
   RETURN handle

STATIC PROCEDURE StateAt( phase )
   LOCAL name, result
   FOR EACH name IN { "COLLISIONTEN", "EXISTINGTEN" }
      result := NIL
      IF hb_IsFunction( name )
         result := hb_ExecFromArray( name, {} )
      ENDIF
      Emit( phase, name, __dynsGetIndex( name ) > 0, hb_IsFunction( name ), result )
   NEXT
   RETURN

STATIC PROCEDURE Emit( ... )
   OutStd( hb_jsonEncode( { ... } ) + Chr( 10 ) )
   RETURN

FUNCTION ExistingTen()
   RETURN "host"

#pragma BEGINDUMP
#include "hbapi.h"
#include "hbapiitm.h"
HB_FUNC( OWNSLOOKUP )
{
   PHB_DYNS entry = hb_dynsymFindName( hb_parc( 1 ) );
   PHB_SYMB symbol = hb_itemGetSymbol( hb_param( 2, HB_IT_SYMBOL ) );
   hb_retl( symbol && entry && hb_dynsymSymbol( entry ) == symbol );
}
#pragma ENDDUMP
