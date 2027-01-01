# N8.1 · Previsões independentes na base 895acf3c

Inspeção manual dos originais antes do produto. Universo primário de
quatro rotinas, todas as bifurcações e relações emitidas nelas e censo
separado das duas unidades. Avaliar por destino, inclusive multiplicidade,
não só por quantidade. Reservar unidade de outra família do Core fora
de RTL e utils para previsão após o SHA.

* utils/hbtest/hbtest.hbp original, 13 PRG e um C, -q0 -w3 -es2 -kmo.
  Main 109. IF 116,119,122 podem saltar atribuições e reconvergir.
  Ajuda 126–131, seis alternativas OR. Caminho de ajuda passa por
  133 e termina em 140. Outro chega a 145 e 147 em sequência normal
  se as chamadas voltarem, saída 179. Não exigir seis linhas distintas.
* src/rtl/browse.prg, src/rtl/Makefile e config/rules.mk, Linux GCC
  HB_BUILD_DEBUG=yes, -i include -n1 -q0 -w3 -es2 -kmo -i- -gc3.
  Compilação individual confirmada. Sem debug há -l. Não extrapolar
  ao produto hbrtl. ExitKey 371, SWITCH 375, 376→377, 378→379,
  380 e 381→382, sem correspondência→385. IIF em 377,379,385.
  S2 em 356:15 já lista quatro retornos, sem essa partição.
* Skipped 403, laços 412 e 425, 422 e 430 voltam ao teste,
  EXIT 420 e 428 saem rumo a 435. Browse 84 cria bloco, não
  atravessa a chamada interna no fluxo normal da criadora.
* Excluir C, link, chamadas interprocedurais, valores, despacho,
  exceções e braços PP inativos por falta de prova intraprocedural.
  Ausência ou eliminação sem testemunho fica em aberto.
