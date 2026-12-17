PROCEDURE Main()
   LOCAL motivo
   BEGIN SEQUENCE
      OutStd( "Pedido", "CORPO", hb_eol() )
      BEGIN SEQUENCE
         OutStd( "Item", "CORPO", hb_eol() )
         BREAK "invalido"
      RECOVER USING motivo
         OutStd( "Item", "TRATAMENTO", hb_eol() )
         OutStd( motivo, hb_eol() )
      ALWAYS
         OutStd( "Item", "FINAL", hb_eol() )
      END SEQUENCE
      OutStd( "Pedido", "CORPO", hb_eol() )
   ALWAYS
      OutStd( "Pedido", "FINAL", hb_eol() )
   END SEQUENCE
   RETURN
