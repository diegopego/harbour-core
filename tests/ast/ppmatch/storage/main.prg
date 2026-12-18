PROCEDURE Main( entrada, saida )
   LOCAL itens
   IF entrada == "-"
      itens := Amostra()
   ELSE
      itens := hb_Deserialize( hb_MemoRead( entrada ) )
   ENDIF
   OutStd( Descrever( itens[ 1 ] ), Descrever( itens[ 2 ] ), Descrever( itens[ 3 ] ), hb_eol() )
   IF ! hb_MemoWrit( saida, hb_Serialize( itens ) )
      ErrorLevel( 1 )
   ENDIF
   RETURN
