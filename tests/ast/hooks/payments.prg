#include "business.ch"
#xcommand PAY <amount> TO <balance> IF <state> => SAVE <balance> FROM <amount> WHEN <state> IS 1

FUNCTION PayInvoice( nAmount, nBalance, nStatus )
   PAY nAmount TO nBalance IF nStatus
   RETURN nBalance
