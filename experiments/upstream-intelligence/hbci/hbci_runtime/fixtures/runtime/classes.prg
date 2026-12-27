#include "hbclass.ch"

PROCEDURE CheckClasses()
   LOCAL a := { Child():New(), Other():New(), Middle():New() }
   LOCAL cSelector := "Result"
   LOCAL o, xResult
   LOCAL nSend := 0
#ifdef HBCI_TRACE_FIXTURE
   HBCI_FIXTURE_TRACE( .T. )
#endif
   FOR EACH o IN a
      nSend++
      MarkSend( nSend )
      xResult := __objSendMsg( BeginSend( o, cSelector, nSend, __FILE__, __LINE__ ), cSelector )
      ? "dispatch", xResult
      ? "send-end", nSend
      MarkSend( 0 )
   NEXT
#ifdef HBCI_TRACE_FIXTURE
   HBCI_FIXTURE_TRACE( .F. )
#endif
   RETURN

STATIC FUNCTION BeginSend( o, cSelector, nSend, cFile, nLine )
   ? "send-begin", nSend, hb_FNameNameExt( cFile ), nLine, o:ClassName(), cSelector
   RETURN o

STATIC PROCEDURE MarkSend( nSend )
#ifdef HBCI_TRACE_FIXTURE
   HBCI_FIXTURE_SEND_MARK( nSend )
#else
   HB_SYMBOL_UNUSED( nSend )
#endif
   RETURN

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
   LOCAL cFrame := hb_methodName( 1 )
#ifdef HBCI_TRACE_FIXTURE
   HBCI_FIXTURE_ENTRY_MARK( cName, cFrame )
#endif
   ? "method", cName, cFrame
   RETURN xValue
