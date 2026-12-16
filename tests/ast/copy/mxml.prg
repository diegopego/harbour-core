PROCEDURE Main()
   LOCAL node := mxmlNewElement( NIL, "root" )
   LOCAL original := { "a" => { 1 } }, retrieved
   mxmlSetUserData( node, original )
   original[ "a" ][ 1 ] := 2
   retrieved := mxmlGetUserData( node )
   OutStd( hb_ntos( retrieved[ "a" ][ 1 ] ) + hb_eol() )
   retrieved[ "a" ][ 1 ] := 3
   OutStd( hb_ntos( mxmlGetUserData( node )[ "a" ][ 1 ] ) + hb_eol() )
   mxmlDelete( node )
   RETURN
