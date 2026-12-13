#ifdef OTHER_AUDIT
   #define AUDIT
#endif
#include "rules.ch"

PROCEDURE Other()
   LOCAL cNome := "second"
   REGISTRE cNome COM "other"
   LEIA NOME
   RETURN
