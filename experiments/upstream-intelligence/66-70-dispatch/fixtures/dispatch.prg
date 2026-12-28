#include "hbclass.ch"
#include "delta.ch"

PROCEDURE Main()
   LOCAL o := Middle():New(), c := Child():New(), i, x, n := 0
   LOCAL b := Factory( o ), other := Factory( c )
   LOCAL ref := @Via(), unused := @NeverCalled()
   LOCAL name := "Res"
   LOCAL split := SplitClass()
   HB_SYMBOL_UNUSED( unused )
   o:callback := b
   Mark( "store", Identity( o ), Identity( o:callback ) )
   x := o:Result( 1 ) + o:Result( 2 )
   Mark( "sum", x )
   FOR i := 1 TO 2
      x := o:Result( i )
      Mark( "loop", x )
   NEXT
   Mark( "nested", c:Result( 3 ) )
   Mark( "literal", __objSendMsg( o, "Result", 4 ) )
   Mark( "computed", __objSendMsg( c, name + "ult", 5 ) )
   Unknown( o, "MissingSelector" )
   Mark( "split", split:Result( 6 ) )
   Mark( "via", Eval( ref, o:callback, @n ), n )
   Mark( "via", Via( b, @n ), n )
   Mark( "via", Via( other, @n ), n )
   RETURN

STATIC PROCEDURE Unknown( obj, selector )
   IF __objHasMsg( obj, selector )
      __objSendMsg( obj, selector )
   ELSE
      Mark( "unknown", selector )
   ENDIF
   RETURN

STATIC FUNCTION Factory( obj )
   LOCAL count := 0
   LOCAL block := {| me, out | count++, Mark( "capture", Identity( me ), Identity( obj ), count ), ;
      out := obj:Result( count ) }
   Mark( "create", Identity( block ), Identity( obj ) )
   RETURN block

STATIC FUNCTION Via( cb, dest )
   Mark( "pass", Identity( cb ) )
   RETURN Eval( cb, cb, @dest )

STATIC FUNCTION NeverCalled()
   RETURN -1

CREATE CLASS Parent
   VAR callback
   METHOD Result( n ) INLINE Body( Self, "Parent", hb_methodName(), __LINE__, n, n + DELTA )
ENDCLASS

CREATE CLASS Middle INHERIT Parent
ENDCLASS

CREATE CLASS Side
   METHOD Result( n ) INLINE Body( Self, "Side", hb_methodName(), __LINE__, n, -1 )
ENDCLASS

CREATE CLASS Child INHERIT Parent, Side
   METHOD Result( n )
   METHOD Own() INLINE 20
ENDCLASS

METHOD Result( n ) CLASS Child
   Mark( "enter", Identity( Self ), hb_methodName(), __LINE__, n )
   RETURN Body( Self, "Child", hb_methodName(), __LINE__, n, ::Own() + ::Super:Result( n ) )

STATIC FUNCTION Body( obj, provider, frame, line, input, output )
   Mark( "body", Identity( obj ), provider, frame, line, input, output )
   RETURN output

STATIC FUNCTION SplitClass()
   LOCAL maker := HBClass():New( "SplitClass" )
   maker:AddMethod( "Result", @ExternalResult() )
   maker:Create()
   RETURN maker:Instance()

PROCEDURE Mark( ... )
   RecordEvent( hb_jsonEncode( { ... } ) )
   RETURN
