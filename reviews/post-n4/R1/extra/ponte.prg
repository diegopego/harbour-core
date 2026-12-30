FUNCTION Porto( caixa )
   LOCAL guia := Ponte( caixa )
   RETURN guia

STATIC FUNCTION Ponte( caixa )
   LOCAL via := Lacre( caixa )
   RETURN via

STATIC FUNCTION Lacre( item )
   RETURN item + 9
