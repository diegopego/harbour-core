// Only invoked by VALIDAR. A caller can recover with BEGIN SEQUENCE.
FUNCTION PMRangeCheck( valor, minimo, maximo, dominio )
   IF ValType( valor ) != "N"
      Break( dominio )
   ELSEIF !( valor >= minimo .AND. valor <= maximo )
      Break( dominio )
   ENDIF
   RETURN valor
