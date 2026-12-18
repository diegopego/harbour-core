#include "business.ch"

FUNCTION UpdateOrder( nTotal, nPrice, nQty, nState )
   SAVE nTotal FROM nPrice * nQty + 1 WHEN nState IS 2
   nTotal := nTotal + 1
   RETURN nTotal
