#include "peso.ch"
FUNCTION Carga( bruto AS NUMERIC, tara )
   LOCAL saldo AS NUMERIC := bruto - tara
   LOCAL taxa := QUOTA
   RETURN Pesa( saldo ) + Pesa( taxa )

STATIC FUNCTION Pesa( saldo )
   RETURN Dobra( saldo )

STATIC FUNCTION Dobra( valor )
   RETURN valor * 2
