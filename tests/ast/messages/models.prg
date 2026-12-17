#include "hbclass.ch"

CREATE CLASS Esquerda
   METHOD Valor() INLINE 10
   METHOD ViaSelf()
ENDCLASS

METHOD ViaSelf() CLASS Esquerda
   RETURN ::Valor()

CREATE CLASS Direita
   METHOD Valor() INLINE 20
ENDCLASS

CREATE CLASS Dupla FROM Esquerda, Direita
   METHOD ViaSuper() INLINE ::Super:Valor()
   METHOD ViaDireita() INLINE ::Direita:Valor()
ENDCLASS

CREATE CLASS Inversa FROM Direita, Esquerda
ENDCLASS

CREATE CLASS Especial FROM Esquerda
   METHOD Valor() INLINE 30
   METHOD Anterior() INLINE ::Super:Valor()
ENDCLASS

CREATE CLASS Outra
   VAR nDado INIT 4
   ACCESS Valor INLINE ::nDado
   ASSIGN Valor( n ) INLINE ::nDado := n
ENDCLASS
