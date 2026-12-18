#include "roles.ch"
PROCEDURE Main()
   LOCAL o := Catalog():New()
   REPORT o USING Price
   RETURN
