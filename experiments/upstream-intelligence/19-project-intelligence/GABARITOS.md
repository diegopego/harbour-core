# Gabaritos independentes

Os pontos vêm dos fontes e das definições da toolchain a conferir.

| Entrada | Resultado esperado |
| --- | --- |
| `one.prg:4,6` | Referência e chamada a PROJECTTWO, uma candidata em two |
| `two.prg:5` | Chamada a PROJECTONE, candidata em one |
| `one.prg` e `two.prg` | REPEATEDSTATIC local em cada unidade, IDs distintos |
| `one.prg:8` | NOPROVIDER externo sem candidato e AMBIGUOUSPROVIDER com dois |
| CH compartilhado | Mudança e sombreamento invalidam one e two, conservando duplicate |
| Alteração pública e remoção | Candidatos passam de dois para um e então zero. Fatos históricos permanecem acessíveis. |
| `cycle-left.prg` e `cycle-right.prg` | Cada chamada cruzada é candidata antes do link. Os dois links comprovam alvos Harbour em objetos da outra unidade. |
| `choice.prg:2,3` | A mesma entrada da tabela serve a uma tomada de referência e a uma chamada. Mesmo objeto em duas ordens de archive seleciona A e B. |
| `alert.prg:57,130` | HB_COLORINDEX liga a `colorind.c:49` |
| `alert.prg:80,153` | HB_GTALERT liga a `gtfunc.c:114`. A chamada C dentro do wrapper liga `hb_gtAlert` em `gtapi.o`. |
| `alert.prg:58,131` | Caso adicional HB_STRREPLACE liga a `strrepl.c:54` |
| `tgetlist.prg:206` | SETTLE vem do seletor físico, com destino dinâmico inconclusivo |
| Construção de HBGetList | A expansão de AddMethod para Settle traz a referência da rotina de implementação. |
| Falhas | Compilação inválida, fluxo misturado ou truncado, interrupção e atualização antiga preservam a coerência e os resultados históricos. |

Os gabaritos completos de variáveis, acessos, escopos, capturas e paridade
do 18B são executados por referência através de `regression.py`.

Em embedded.prg:2 e :6, o símbolo selecionado ganha entrada local na
tabela, relocação no objeto e definição C com origem física no PRG.
