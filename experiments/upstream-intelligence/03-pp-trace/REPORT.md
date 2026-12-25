# Upstream 03 — De qual argumento veio cada token expandido?

Em PAIR, o pré-processador identifica o argumento no evento de cópia,
e a sequência de `hb_pp_tokenGet` permite atribuir cada token entregue
à cópia que o produziu. O intervalo físico exige observar também a
entrada. No caso com CRLF, tabulação e UTF-8, essa observação recuperou
os bytes exatos dos dois identificadores. A instrumentação de origem
física cobre os identificadores simples da matriz.

| Pergunta | Decisão | Evidência |
| --- | --- | --- |
| 1. A cópia distingue a ordem de `a` e `b`? | Sim, pelo nome do marcador de resultado e pela relação entre a entrada capturada e a cópia. | O índice nativo ficou `1,2` nas duas versões. Os nomes saíram `a,b` e `b,a`. `hb_pp_resultMarkerNew` numera marcadores distintos conforme aparecem no resultado. |
| 2. Dá para seguir a cópia até o token entregue? | Sim para PAIR e para cadeias observadas de cópias regulares sobreviventes. | A ligação requer observar a identidade no retorno de `hb_pp_tokenGet`. O caso aninhado que concatena fragmentos perde essa origem simples. |
| 3. Dá para recuperar arquivo e intervalo físico? | Sim para os identificadores cobertos pela variante que observa a leitura, inclusive no caso CRLF com tabulação e UTF-8. | Houve abstenção para concatenação, literais de regra e a linha com CR interno removido. |

[Dados e decisões por caso](results/observations.json)

## Controle A e PAIR

Os dois programas foram executados em diretórios independentes, ambos
com nomes `pair.prg` e `pair.ch`. O fluxo público de tokens, PPO, PPT,
diagnósticos, C emitido e execução coincidiram byte a byte. A sonda
pública informa a invocação e a expansão e o callback confirma o
include. Uma leitura do CH integral revela a alteração nos marcadores
de resultado. A equivalência é das saídas observadas, que não contêm
o texto integral desse CH.

| Regra | Ordem observada em B | Vínculos de B no retorno | Intervalos da variante física | Confirmação de C |
| --- | --- | --- | --- | --- |
| `<a> + <b>` | `a,b` | Seq. 20, ID 1→2 por `a`; seq. 24, ID 7→8 por `b` | `pair.prg [74,78)`, `[82,86)` | `TT`. Editar o primeiro dá `LT`, editar o segundo dá `TR` |
| `<b> + <a>` | `b,a` | Seq. 20, ID 1→2 por `b`; seq. 24, ID 7→8 por `a` | `pair.prg [82,86)`, `[74,78)` | `TT`. Editar o primeiro dá `TL`, editar o segundo dá `RT` |

IDs recomeçam em cada execução. A sequência vem do fluxo público
naquele processo. Cada chamada copiada tem três tokens, o identificador
e os dois parênteses, e o exemplo mostra o vínculo do identificador.
O teste negativo inverteu os dois destinos de origem de PAIR normal
e a avaliação marcou **2 erros em 2**, com ambos os valores iguais a
`Tick`.

## Observação B por etapa

`hb_pp_matchResultGet` consulta a captura pelo índice de marcador e
pela ocorrência em um grupo opcional. Em `hb_pp_matchResultAdd`,
a cópia regular tem a entrada e o clone disponíveis antes que os
ponteiros avancem. `hb_pp_patternReplace` delimita a expansão e
`hb_pp_patternStuff` também clona literais da regra por um caminho
diferente. O verificador viu 30 de 30 ocorrências de marcador na ordem
esperada na matriz, sem faltas, erros ou ocorrências extras.

A primeira versão registrou, no controle OUTER→JOIN, as relações
1→2 e 3→4, depois 2→5 e 4→6. O PPT mostrou `Left Hit` virar
`LeftHit`. A liberação de 5 e 6 não informa se ou quando algum deles
foi entregue. O segundo ponto de observação é o retorno de
`hb_pp_tokenGet`. A trilha também invalida o ID ligado ao valor
anterior quando `hb_pp_tokenSetValue` reescreve um token, como no
primeiro operando da concatenação. No controle OUT→INNER, a cópia
regular sobreviveu em duas etapas, e a chamada literal ficou sem
vínculo de cópia. A liberação encerra a identidade antes que o
alocador possa reaproveitar o endereço. O teste observou reuso de
endereço e manteve IDs distintos. Os endereços ficaram dentro do
observador.

| Etapa | Alvo avaliado | Acertos | Erros | Desconhecidos | Extras |
| --- | --- | ---: | ---: | ---: | ---: |
| `copy` | Ocorrências de marcador de resultado | 30/30 | 0 | 0 | 0 |
| `copy` | Cadeia de cópia até o identificador final | 0/34 | 0 | 34 | 0 |
| `output` | Cadeia de cópia até o identificador final | 25/34 | 0 | 9 | 0 |
| `output` | Arquivo e intervalo físico | 0/34 | 0 | 34 | 0 |
| `physical` | Arquivo e intervalo físico | 25/34 | 0 | 9 | 0 |

O denominador de 34 conta ocorrências de identificadores sentinela no
fluxo final. Em `output`, as duas chamadas diretas ficam sem cadeia
de cópia. Em `physical`, ambas ganham intervalo, mas os dois
identificadores da linha com CR interno ficam sem coordenada.
Os extras na tabela são atribuições indevidas nas posições avaliadas.
Os demais tokens da trilha preservam a evidência de execução e estão
fora dessa contagem de precisão.

## Gabarito, B e reexecução C

| Caso | Gabarito físico | B, cadeias e intervalos | C, edição independente |
| --- | --- | --- | --- |
| PAIR normal e invertido | Duas origens distintas por versão | 2/2 cadeias e 2/2 intervalos por versão | `LT,TR` e `TL,RT` |
| DOUBLE | Dois usos de um intervalo | 2/2 cadeias com a mesma raiz e 2/2 intervalos iguais | Uma edição faz `TT` virar `LL` |
| Diretas | Dois intervalos | 0/2 cadeias e 2/2 intervalos distintos | `LT` e `TL` |
| Série e série invertida | Quatro origens em uma linha por versão | 4/4 cadeias e intervalos por versão. Só o segundo par inverte. | Edições no primeiro par preservam o efeito. No segundo, `TTLT` e `TTTL` trocam de lugar. |
| Duas unidades, perfil simples | Um argumento por PRG e um literal do CH ativo | 1/2 cadeias e intervalos por unidade | `TR` vira `LR` ao editar o argumento ou `TL` ao editar o literal ativo. |
| Duas unidades, `REPEAT` | Mesmo argumento duas vezes e um literal do CH ativo | 2/3 cadeias e intervalos por unidade | `TTL` vira `LLL` pelo argumento ou `TTR` pelo literal ativo. |
| CRLF, tabulação e UTF-8 | `layout.prg [86,90)` e `[94,98)` | 2/2 cadeias e intervalos | `LT` e `TL`. Editar o comentário mantém `TT`. |
| CR interno | A primeira origem contém `Ti\rck` no arquivo | 2/2 cadeias, 0/2 intervalos | `LT` e `TL`. |
| OUTER→JOIN e literal | Resultado composto por dois fragmentos e uma chamada do CH | 0/2 cadeias finais e intervalos. B observou quatro arestas intermediárias. | `LT` vira `RT` ou `AT` ao editar um fragmento e `LL` ao editar o literal. |
| OUT→INNER e literal | Uma origem copiada duas vezes em sequência e uma chamada do CH | 1/2 cadeias e intervalos. A primeira cadeia atravessa ambas as expansões. | `LT` pelo argumento, `TL` pelo literal. |

As 41 mutações foram verificadas no fluxo público, no C emitido e em
execução. Editar o PRG vizinho ou o ramo inativo do CH preservou os
resultados nos quatro controles de perfil. A comparação direta
× DOUBLE preservou o fluxo de tokens, o PPO, o C e a execução. Seu
PPT distinguiu a substituição. A comparação das séries mudou o PPT
da segunda invocação. A paridade de B foi testada com o controle da
própria entrada em 14 casos/perfis e em um erro de include. Em cada
um coincidiram o fluxo público, PPO, PPT, diagnósticos e código de
saída das sondas. O erro de include apareceu no stdout do cliente,
com status 1 nos cinco modos. O C e os executáveis foram obtidos
com o compilador e o hbmk2 locais, fora da ligação instrumentada.

## Coordenadas e custo

O PP descarta CR em `hb_pp_readLine` e também pode remover o BOM.
O `HB_PP_TOKEN` guarda valor, tipo, tamanho e espaços. A variante
física anota a posição real do arquivo na entrada de uma linha
e usa o cursor do lexer nativo no ramo de identificador simples.
No caso CRLF, a posição do próximo começo de linha já inclui os
dois bytes do fim anterior. Tabulação e bytes UTF-8 anteriores
ao identificador permanecem no buffer. CR interno, remoção de
BOM e leitura com buffer preexistente desabilitam a atribuição
na linha correspondente. Espaços, ordem dos marcadores e busca
textual não entram no cálculo. A variante publica intervalos de
bytes e não inventa coordenadas para a saída de concatenação.

A amostra mede processos independentes com zero e 128 expansões,
nove rodadas intercaladas, GCC 13.3.0 com `-O2 -g0` e as mesmas
opções do cliente. A mediana com zero expansões inclui a inicialização
e a leitura da fixture mínima. A diferença de medianas dividida por
128 inclui leitura adicional, processamento e escrita dos canais.
Os dados refletem a execução local, com arquivos em `/tmp`.

| Modo | Mediana 0 (ms) | Mediana 128 (ms) | Incremento (µs por expansão) | Bytes de eventos 0 / 128 |
| --- | ---: | ---: | ---: | ---: |
| `official` | 1.951 | 3.615 | 13.00 | 0 / 0 |
| `copy` | 1.527 | 4.483 | 23.09 | 0 / 38658 |
| `output` | 1.580 | 4.199 | 20.46 | 1071 / 63859 |
| `physical` | 1.616 | 4.197 | 20.16 | 2750 / 85785 |

A prova completa foi repetida em uma área vazia. Os dados de origem,
controles, hashes e tamanhos de trilha coincidiram entre as execuções.
A diferença incremental do controle variou de 13,00 a 21,11 µs por
expansão entre as duas provas. A amostra é insuficiente para estimar
com estabilidade a sobrecarga de tempo do observador. Os 869 arquivos
ignorados inventariados preservaram conteúdo e estado durante as
duas provas. [Segunda execução](results/repeat.json)

Para responder sobre a edição de PAIR, o Codex pode citar o arquivo,
o intervalo de cada identificador e o que a mutação isolada alterou.
Em uma nova consulta, uma cadeia copiável sem observação da entrada
sustenta uma resposta de identidade. Para sugerir edições físicas de
literais de regra, concatenações ou entradas normalizadas que perderam
coordenadas, é preciso se abster ou testar mutações independentes em
intervalos já conhecidos. O menor próximo teste é conservar a posição
física do literal no clone de `hb_pp_patternStuff` e verificar o
mesmo CH nos dois perfis, mantendo concatenação fora desse teste.
[Experimentos e refutação inicial](EXPERIMENTS.md) · [Reprodução](README.md)
