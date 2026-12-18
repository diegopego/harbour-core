#include "hbclass.ch"
CREATE CLASS Catalog
   METHOD Price() INLINE "original"
   METHOD QuotePrice() INLINE "redirected"
ENDCLASS
