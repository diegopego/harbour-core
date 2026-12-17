#include "precos.ch"

PROCEDURE Main()
   COM PRECO Varejo
      COTAR 100
      COM PRECO Atacado
         COTAR 100
      FIM PRECO
      COTAR 100
   FIM PRECO
   VERIFICAR PRECOS
   RETURN
