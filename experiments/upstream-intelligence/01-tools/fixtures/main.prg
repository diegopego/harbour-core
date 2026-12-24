#include "shared.ch"

PROCEDURE Main( cName )
   ? "choice=" + Choice()
   ? "shared=" + PICK LOCAL
   ? "public=" + PublicChoice()
   ? "constant=" + IIF( .T., "kept", Removed() )
   ? "duplicate=" + LTrim( Str( DOUBLE( Number() ) ) )
   ? "runtime=" + iif( hb_IsFunction( cName ), hb_ExecFromArray( cName ), "missing" )
RETURN

#ifdef LOCAL_CHOICE
STATIC FUNCTION Choice()
RETURN "static"
#endif

STATIC FUNCTION Number()
RETURN 3
