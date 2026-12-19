#include "hbclass.ch"
CREATE CLASS IndexedText
   OPERATOR "[]" ARG pos INLINE SubStr( Self, pos, 1 )
ENDCLASS
PROCEDURE EnableText()
   ASSOCIATE CLASS IndexedText WITH TYPE CHARACTER
   RETURN
