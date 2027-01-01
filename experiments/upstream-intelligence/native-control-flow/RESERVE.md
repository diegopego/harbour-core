# N8.4 · Antes da consulta

Produto f417d918f81d881bfa19136a6c9fee2e8efbf84a. Família tests,
originais em receita individual privada de mesma configuração da RTL.

* while.prg 7 deve admitir o corpo 8 e a saída para 11. De 8
  esperamos retorno ao teste e de 11 nenhuma continuação normal.
* ifelse.prg TestValue, decisões 16, 19, 22 e 25 com alternativas
  17 ou 19, 20 ou 22, 23 ou 25, 26 ou 29 respectivamente, com
  possíveis marcas intermediárias. As cinco impressões devem alcançar
  32 e depois o terminal 34. Main separado, laço em 8–10 antes de 12.

## Segundo congelamento

Produto 66b12ade04d1bb9c5cb6859acf31632c4a83d8bd após corrigir o
transporte de candidatos S4. Repetir as anteriores. Em fornext.prg
esperar quatro ciclos estruturais com corpos 15, 21, 27, 33 e saídas
18, 24, 30, 36, depois terminal 38. Mesmo na linha 33 não usar
valores para remover um caminho. Em switch.prg verificar 26, entradas
27 e 30 e possibilidade de seguir a 32 sem correspondência. EXIT 29
deve pular 30. Em 36 esperar três destinos 37, 39 e 41 e continuação
de 38 para 39. Sem hipótese sobre outros switches.
