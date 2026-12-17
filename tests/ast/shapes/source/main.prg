PROCEDURE Main()
   LOCAL p := Produto()
   LOCAL f := Fornecedor()
   LOCAL a := Total( p, f )
   OutStd( a[ 1 ], a[ 2 ], a[ 3 ], a[ 4 ], a[ 5 ], Ajuste( p ), hb_eol() )
   RETURN
