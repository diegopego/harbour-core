#include "hbclass.ch"
#include "fields.ch"

PROCEDURE Main()
   LOCAL a := { 18 }, b := { 99, 88 }, o := Produto():New()
   LOCAL cMsg := "Preco", x, n := 0
   LOCAL record := 1, let := 2, pure := 3, in := 4, mut := 5
   LOCAL inout := 6, move := 7, frozen := 8, require := 9, ensure := 10
   PRIVATE mArray := a, mObject := o

   FOR EACH x IN a
      n += x
   NEXT
   OutStd( "names", record + let + pure + in + mut + inout + move + frozen + require + ensure, n, hb_eol() )
   OutStd( "fields", a~>Preco, b~>Preco, b[ 2 ], o:Preco, o:&cMsg, o:ReadPrice(), hb_eol() )
   OutStd( "accessors", ProdutoPreco( a ), ServicoPreco( b ), hb_eol() )
   WITH OBJECT o
      OutStd( "with", :Preco, hb_eol() )
   ENDWITH
   OutStd( "dot", .5 * 2, .T. .AND. .T., hb_eol() )
   FOR EACH x IN { "mArray[1]", "mObject:Preco", "mArray~>Preco", "mArray.Preco", "mArray:Preco", ".5 * 2" }
      RunMacro( x )
   NEXT
   RETURN

STATIC PROCEDURE RunMacro( cExpr )
   LOCAL err, value, old := ErrorBlock( {|e| Break( e ) } )
   BEGIN SEQUENCE
      value := &( cExpr )
      OutStd( cExpr, value, hb_eol() )
   RECOVER USING err
      OutStd( cExpr, "error", err:subCode, hb_eol() )
   END SEQUENCE
   ErrorBlock( old )
   RETURN

CREATE CLASS Produto
   VAR Preco INIT 25
   METHOD ReadPrice() INLINE ::Preco
ENDCLASS
