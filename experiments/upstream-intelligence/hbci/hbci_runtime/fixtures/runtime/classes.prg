#include "hbclass.ch"

PROCEDURE CheckClasses()
   LOCAL a := { Child():New(), Other():New(), Middle():New() }
   LOCAL cSelector := "Result"
   LOCAL o, xResult
   LOCAL nSend := 0
   FOR EACH o IN a
      nSend++
      xResult := __objSendMsg( BeginSend( o, cSelector, nSend, __FILE__, __LINE__ ), cSelector )
      ? "dispatch", xResult
      ? "send-end", nSend
   NEXT
   RETURN

STATIC FUNCTION BeginSend( o, cSelector, nSend, cFile, nLine )
   ? "send-begin", nSend, cFile, nLine, o:ClassName(), cSelector
   RETURN o

CREATE CLASS Parent
   METHOD Result() INLINE ( TraceMethod( "Parent.Result", 11 ) )
ENDCLASS

CREATE CLASS Other
   METHOD Result() INLINE ( TraceMethod( "Other.Result", 12 ) )
ENDCLASS

CREATE CLASS Middle INHERIT Parent
ENDCLASS

CREATE CLASS Child INHERIT Parent, Other
   METHOD Result()
   METHOD Own() INLINE 20
ENDCLASS

METHOD Result() CLASS Child
   TraceMethod( "Child.Result", NIL )
   RETURN ::Own() + ::Super:Result()

STATIC FUNCTION TraceMethod( cName, xValue )
   ? "method", cName, hb_methodName( 1 )
   RETURN xValue
