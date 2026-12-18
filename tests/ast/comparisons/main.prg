#include "vendor/api.ch"

PROCEDURE Main()
   SET EXACT OFF
   Verify( "ABC", "AB" )
   SET EXACT ON
   Verify( "ABC", "AB" )
   RETURN

STATIC PROCEDURE Verify( a, b )
   OutStd( hb_jsonEncode( { IgualExato( a, b ), DiferenteExato( a, b ), ;
      hb_LeftEq( a, b ), hb_LeftEq( b, a ), hb_LeftEq( a, "" ), ;
      IgualExato( "AB ", "AB" ), hb_LeftEq( "AB ", "AB" ), ;
      VendorCode( "A" ), LIB_TEST( IgualExato( "A", "A" ) ) } ) + hb_eol() )
   RETURN
