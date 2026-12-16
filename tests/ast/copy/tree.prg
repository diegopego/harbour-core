PROCEDURE Main()
   LOCAL root := TXMLNode():New( , "root", { "id" => "a" } )
   LOCAL child, node, tree
   root:AddBelow( TXMLNode():New( , "first" ) )
   root:AddBelow( TXMLNode():New( , "last" ) )
   node := root:Clone()
   tree := root:CloneTree()
   OutStd( "attributes=" + ValType( node:aAttributes ) + hb_eol() )
   FOR EACH child IN { root, tree }
      node := child:oChild
      DO WHILE node != NIL
         OutStd( node:cName + "/" )
         node := node:oNext
      ENDDO
      OutStd( hb_eol() )
   NEXT
   node := __objClone( root:oChild )
   OutStd( "generic-parent=" + node:oParent:cName + hb_eol() )
   OutStd( "generic-next=" + node:oNext:cName + hb_eol() )
   node:oParent:SetAttribute( "id", "b" )
   OutStd( "original-id=" + root:GetAttribute( "id" ) + hb_eol() )
   RETURN
