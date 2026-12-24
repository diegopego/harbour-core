# Upstream 02 — Origem de usos no pré-processador oficial

**Decisão.** Use PPO, PPT e dependências para ver a expansão, localizar
a invocação e selecionar unidades para recompilar. Use C emitido ou
execução para verificar etapas posteriores. Para vincular cada token
expandido a um intervalo físico em geral, falta uma observação nativa
que associe cada cópia ao intervalo capturado pela regra. A troca de
dois argumentos iguais preservou todas as saídas comparadas e mudou
qual chamada respondia à edição.

## O que a interface expõe

O compilador configura callbacks, instala as regras embutidas ou lê
`-u`, inicializa defines dinâmicos, aplica `-d` e `-undef:`, lê
extensões `-u+` quando fornecidas, e marca a base de regras.
`-i` configura a busca. A sonda reproduz essa ordem para o subconjunto
exercitado, com regras padrão ou explícitas, defines simples, plataforma
do build e modo Harbour padrão. Os casos dispensam opções de pragma,
regras adicionais `-u+` e C inline. O callback de include é a origem
da lista usada pelo compilador em `-gd`. O compilador deduplica a lista.
A sonda registra a ordem em que o callback recebe os nomes, inclusive o
arquivo principal. Os callbacks de abertura, fechamento, diagnóstico,
dump, inline e configuração têm os argumentos publicados no cabeçalho.
Eles dão contexto de entrada ou de evento. Nenhum fornece a
correspondência entre um token expandido e um intervalo. O PP de runtime
`__PP_PROCESS` usa `hb_pp_parseLine` para devolver texto.
[Configuração do compilador](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c#L362-L434)
· [Opções -i e defines](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/cmdcheck.c#L848-L951)
· [Callbacks](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbpp.h#L81-L120)
· [PP de runtime](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib.c#L257-L282)

`HB_PP_TOKEN` e as funções de consumo estão no cabeçalho público.
`PHB_PP_STATE` é opaco para o cliente. Arquivo, cursor do leitor,
listas de regras e marcadores capturados pertencem à implementação.
Internamente o PP lê e tokeniza, trata diretivas e includes, descarta
ramos inativos e tenta concatenação, defines, traduções e comandos.
`hb_pp_tokenGet` entrega o resultado e pode liberar o token anterior
na próxima chamada. A sonda copia os valores para o registro antes
de avançar. A sequência identifica uma ocorrência naquele fluxo.
`spaces` serve para espaçamento e pode ser reatribuído na expansão.
[Token e estado](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbpp.h#L384-L397)
· [API exportada](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbpp.h#L638-L686)
· [Ordem de expansão](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L5205-L5474)
· [Vida útil e PPO](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L5519-L5565)

| Posição ou relação | Evidência |
| --- | --- |
| Arquivo e linha atuais do leitor | Expostos por `hb_pp_fileName` e `hb_pp_line`. O PP emite também tokens sintéticos `#line`. O consumidor real em `complex.c` lê o token e mantém a posição do compilador a partir de diretivas e fins de linha. |
| Invocação e tipo da operação | Expostos pelo PPT em substituições. Ele imprime arquivo e linha correntes, texto do trecho casado, tipo da operação e texto do resultado. A declaração física da regra ativa em cada substituição é uma hipótese obtida pela leitura das regras e do perfil. |
| Origem física por token | Desconhecida nas saídas de A e B. O lexer de buffer oficial fornece tokens normalizados anteriores à expansão de uma unidade léxica, incluindo a string UTF-8 como um valor. No teste ele ignorou o comentário e a segunda linha independente, e retornou arquivo vazio e linha 0. |
| Intervalos e impacto no universo testado | Demonstrados por reexecução com substituições independentes em bytes conhecidos. O callback e `-gd` listam os CH abertos. A atividade da regra e os usos afetados em cada unidade foram verificados recompilando os dois perfis. |

[Leitor](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L5938-L5955)
· [Tokens de linha](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L5112-L5145)
· [Consumidor do compilador](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/complex.c#L513-L570)
· [Diretivas no consumidor](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/complex.c#L724-L746)
· [Lexer de buffer](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L6191-L6222)

## Refutação por edição

Dos dois pares, o mais simples usa uma expansão com dois marcadores e uma
chamada idêntica em cada argumento. As duas entradas têm o mesmo
`pair.prg` e o mesmo nome de CH. Elas diferem só nos dois bytes que
determinam a ordem dos marcadores na lista de resultado. O resultado
base é `TT` nos dois programas. Ao editar o primeiro `Tick`, as chamadas
passam a `LT` e `TL` respectivamente. Ao editar o segundo, passam a
`TR` e `RT`. As letras vêm das próprias funções em runtime, que
acrescentam uma letra ao contador e devolvem a quantidade de entradas.
As substituições têm efeitos observáveis deliberados.

| Par | A, comparação integral | B, comparação integral |
| --- | --- | --- |
| Duas chamadas diretas × um argumento de DOUBLE, ambas como `comparison.prg` | Mesmo PPO, dependências e C. O PPT só registra a substituição na versão DOUBLE. | Mesmo fluxo de tokens e eventos de include, mesmo PPO. O PPT da sonda registra a mesma diferença de A. |
| `PAIR` com ordem a,b × `PAIR` com ordem b,a | Mesmo PPO, PPT, dependências e C, byte a byte. | Mesmo PPO, PPT e fluxo integral de tokens e eventos de include, byte a byte. |

O fluxo de B inclui sequência, tipo mascarado e bruto, valor e tamanho
em bytes, espaços, índice do marcador, arquivo e linha do leitor, e
ordem e caminho dos eventos de include. A comparação manteve os nomes,
as linhas e todos os eventos de regra do PPT. A interface não entrega
colunas. Uma leitura independente do CH ou uma chamada a `lexNew`
sobre a diretiva modificada revela a diferença textual entre regras.
A colisão é da observação da compilação e da expansão, com os mesmos
tokens brutos na invocação de `PAIR`. A execução diferencial leva a
informação que distingue os vínculos na fixture.
[Fixtures](fixtures/) · [Comparações e hashes](results/observations.json)

## Matriz de ocorrências

A contagem física inclui o alvo na fonte ativa ou a construção física que o
origina. Para IIF, um ramo removido pelo compilador ainda conta no PP.
Em perfis de CH a contagem agrega o argumento e o literal do ramo ativo.
Emissão conta símbolo associado a uma operação de chamada no `-gc3`.
A tabela de símbolos sozinha inclui funções estáticas sem chamadas.
Execução conta eventos das funções sentinela por rodada, salvo a
observação indicada em SEEK e o resultado agregado de DOUBLE antigo.

| Caso | Físicas | Expandidas | Emitidas | Executadas e efeito observado |
| --- | ---: | ---: | ---: | --- |
| Direta única | 1 | 1 | 1 | 1, `T` vira `L` |
| Diretas idênticas | 2 | 2 | 2 | 2, editar a primeira dá `LT`, editar a segunda dá `TL` |
| DOUBLE | 1 | 2 | 2 | 2, uma edição dá `LL` |
| PAIR normal e invertido, cada entrada | 2 | 2 | 2 | 2, `TT` nos dois, sentinelas revelam a inversão |
| Dois PRGs, cada um sem REPEAT | 2 | 2 | 2 | 2, `TR`. Editar o argumento afeta apenas seu próprio PRG. Editar o ramo ativo do CH dá `TL` em ambos. |
| Dois PRGs, cada um com REPEAT | 2 | 3 | 3 | 3, `TTL`. Editar o argumento dá `LLL` no PRG editado. Editar o ramo ativo do CH dá `TTR` nos dois. |
| OUTER, JOIN e literal INTRODUCED | 2 fragmentos no PRG e 1 nome no CH | 2 | 2 | 2, `LT`. Cada fragmento muda a primeira chamada (`RT` ou `AT`). O literal do CH muda a segunda (`LR`). |
| Mesma linha com CRLF, tab e UTF-8 | 2 | 2 | 2 | 2, `TT`. Editar string ou comentário mantém `TT`. A edição na string muda apenas o texto exibido. |
| IIF constante | 2 | 2 | 1 | 1, `T` para ambas as entradas. Editar o ramo morto muda só a ocorrência no PP. |
| IIF variável | 2 | 2 | 2 | 1 por execução. `T` com condição verdadeira, `R` com falsa. |
| SEEK oficial, cada um de três perfis | 2 comandos | 2 | 2 | 2 tentativas verificadas pela busca que encontra a chave em DBFNTX e pelo erro 30 capturado em DBF |
| DOUBLE do Upstream 01 com IIF constante | 2 (`Number` e `Removed`) | 3 | 2 | Contagem dinâmica independente desconhecida. O programa imprime `duplicate=6`. |

Em `layout.prg:4`, as chamadas usam bytes absolutos `[63,67)` e
`[71,75)`. As colunas por byte são `[20,24)` e `[28,32)` e por
caractere `[19,23)` e `[27,31)`. Ambas têm `spaces=1` no lexer.
A string e o comentário têm intervalos próprios no gabarito e zero
chamadas substituídas. No IIF constante, a redução ocorre depois do PP.
A emissão preserva a chamada do ramo escolhido. No controle variável,
cada execução confirma só um ramo.
[Coordenadas](results/coordinates.json)
· [Redução de IIF](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/common/expropt2.c#L1989-L2050)
· [Emissão de chamadas](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/gencc.c#L486-L524)

Entre 36 ocorrências-alvo expandidas nas referências (17 casos/perfis),
a consulta de origem exata por A ou B se abstém em 36, com zero intervalos
emitidos e zero intervalos errados. C testa o vínculo em 27 ocorrências
em fixtures com gabarito e mutações. As 27 correspondem ao impacto
esperado, com 26 origens únicas, 1 origem composta por dois intervalos
e zero intervalos incorretos. As outras 9 ocorrências são dos controles
SEEK e DOUBLE do Upstream 01. Seus intervalos de origem por token ficam
fora da aferição diferencial. Um token repetido por regra conta duas
ocorrências e pode apontar para um único intervalo físico.
[Evidência e classificação por ocorrência](results/observations.json)

## O caso oficial SEEK

PPT identifica os comandos de `seek.prg` nas linhas 11 e 17. PPO mostra
`dbSeek` com três argumentos nas regras embutidas e com dois em
`-ustd.ch`. A regra oficial testa `HB_COMPAT_C53`, definido em
`hbsetup.ch`, que `hbstdgen.ch` carrega ao gerar as regras embutidas.
Ao usar `-ustd-c53.ch` com o define antes do include, reaparecem os três
argumentos. Em `-u`, o compilador lê o CH antes dos defines da linha
de comando. O hbpp autônomo com `-u std.ch` coincide com o perfil explícito
de dois argumentos nas linhas de SEEK. Ele lê o arquivo pedido sem
carregar a configuração usada para as regras embutidas do compilador.
A condição efetiva aqui é `HB_COMPAT_C53`, o que precisa a descrição
de Upstream 01 sobre `HB_EXTENSION`. `-gd` e o callback incluem a cadeia
de cabeçalhos quando as regras são lidas de arquivo. As regras embutidas
já fazem parte do binário. A operação de chamada e os dois desfechos
acima puderam ser verificados com o compilador e os executáveis nativos.
[Regra SEEK](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/std.ch#L345-L352)
· [Configuração C53](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbsetup.ch#L49-L66)
· [Regras embutidas](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbstdgen.ch#L49-L52)
· [hbpp autônomo](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c#L790-L824)

## Primeiro ponto que precisaria de observação

A leitura elimina CR ao preencher o buffer e a criação do token armazena
texto, tamanho, tipo e espaços, sem deslocamento físico. Durante uma
regra, ainda existe uma associação interna entre marcador e faixa de
tokens capturada. Em `hb_pp_matchResultAdd`, a substituição clona essa
faixa e ajusta espaços. `hb_pp_patternStuff` também clona literais da
regra. `hb_pp_patternReplace` serializa o PPT, liga o resultado, libera
os tokens de entrada e limpa as capturas. `hb_pp_concatenateKeywords`
combina os textos e libera o segundo token. Assim, a associação que o
código interno usa temporariamente não faz parte do esquema público,
e a leitura do fonte identifica onde as capturas são descartadas. A
colisão demonstra o limite das interfaces medidas. O arquivo físico
continua disponível como fonte de candidatos e de edições experimentais.
[Leitura física](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L660-L708)
· [Alocação e cópia](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L462-L535)
· [Cópia de marcador](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L4247-L4276)
· [Literal de regra e substituição](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L4390-L4474)
· [Concatenação](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L4702-L4738)

Pergunta mínima para outro spike: mantendo o intervalo original em bytes
desde a leitura, um evento emitido no momento em que `hb_pp_matchResultAdd`
clona cada marcador basta para distinguir as duas ordens de PAIR?
Concatenação e literais podem ser aferidos depois de resolver esse caso.
Este experimento cobre os perfis e as fixtures publicados.
[Comandos para o Codex](README.md) · [Verificações](results/verification.json)
