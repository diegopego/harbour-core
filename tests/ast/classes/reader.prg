#include "hbclass.ch"
#include "reader.ch"

CREATE CLASS ParentReader
   VAR cNome INIT "field"
   METHOD ReadParent()
ENDCLASS

CREATE CLASS ChildReader FROM ParentReader
   METHOD ReadChild()
ENDCLASS

PROCEDURE Main()
   PRIVATE cNome := "dynamic"
   ChildReader():New():ReadChild()
   RETURN

METHOD ReadParent() CLASS ParentReader
   LOCAL cNome := "parent"
   READ BOTH cNome
   READ HIDDEN
   RETURN Self

METHOD ReadChild() CLASS ChildReader
   LOCAL cNome := "child"
   ::Super:ReadParent()
   OutStd( Eval( {| cNome | cNome }, "block" ), hb_eol() )
   READ BOTH cNome
   READ HIDDEN
   RETURN Self
