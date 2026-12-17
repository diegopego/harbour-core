#include "blocos.ch"

#xcommand CONSULTAR => ; PM_VER PP_PILHA
#xcommand PM_VER <lista,...> => #stdout <lista>

PROCEDURE Main()
   CONSULTAR
   BEGIN SEQUENCE NAMED Pedido
      CONSULTAR
      BEGIN SEQUENCE NAMED Item
         CONSULTAR
      RECOVER
         CONSULTAR
      END SEQUENCE NAMED Item
      CONSULTAR
   END SEQUENCE NAMED Pedido
   CONSULTAR
   RETURN
