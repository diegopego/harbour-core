#include "types.ch"

FUNCTION Consulta( n, objeto AS CLASS Outro )
   RETURN n + objeto:Ler()

FUNCTION Herdado( objeto AS CLASS Leitor )
   RETURN objeto:Ler()
