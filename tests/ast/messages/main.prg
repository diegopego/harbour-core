#include "read.ch"
DECLARE Esquerda Valor() ViaSelf()
DECLARE Especial Valor() Anterior()
DECLARE Dupla Valor() ViaSuper() ViaDireita()
DECLARE Inversa Valor()
DECLARE Outra Valor()
DECLARE Direita Valor()

PROCEDURE Main()
   LOCAL a AS CLASS Esquerda := Esquerda():New()
   LOCAL b AS CLASS Especial := Especial():New()
   LOCAL c AS CLASS Dupla := Dupla():New()
   LOCAL d AS CLASS Inversa := Inversa():New()
   LOCAL e AS CLASS Outra := Outra():New()
   LOCAL pol AS CLASS Esquerda := Especial():New()
   LOCAL solto := Especial():New()
   LOCAL msg := "Valor"
   LOCAL outro AS CLASS Direita := Direita():New()

   OutStd( LER VALOR a, LER VALOR b, a:ViaSelf(), b:ViaSelf(), b:Anterior(), hb_eol() )
   OutStd( c:Valor(), d:Valor(), c:ViaSuper(), c:ViaDireita(), hb_eol() )
   WITH OBJECT b
      OutStd( :Valor(), hb_eol() )
   ENDWITH
   OutStd( e:Valor, hb_eol() )
   e:Valor := 77
   OutStd( e:Valor, b:&msg(), hb_eol() )
   OutStd( pol:Valor(), solto:Valor(), LerAlternativa(), hb_eol() )
   OutStd( LER VALOR outro, PorParametro( b ), hb_eol() )
   RETURN

STATIC FUNCTION PorParametro( obj AS CLASS Especial )
   RETURN obj:Valor()
