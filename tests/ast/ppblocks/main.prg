#include "blocos.ch"

PROCEDURE Main()
   LOCAL motivo
   BEGIN SEQUENCE NAMED Pedido
      ESTADO
      BEGIN SEQUENCE NAMED Item
         ESTADO
         BREAK "invalido"
      RECOVER USING motivo
         ESTADO
         OutStd( motivo, hb_eol() )
      ALWAYS
         ESTADO
      END SEQUENCE NAMED Item
      ESTADO
   ALWAYS
      ESTADO
   END SEQUENCE NAMED Pedido
   VERIFICAR BLOCOS
   RETURN
