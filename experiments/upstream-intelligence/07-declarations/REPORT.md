# Upstream 07 — A origem das declarações registradas pelo Harbour

No perfil original de `src/rtl/alert.prg`, o Harbour registrou
`__NONOALERT` como PROCEDURE pública. A ação nativa recebeu
`__NONOALERT` da ocorrência 606 do PP. O nome físico
`__NoNoAlert` ocupa os bytes `[4171,4182)` do arquivo com SHA-256
`c3db3f5bb204ca59f67bae114c7bff5e494975d3dc1a50ed001d10c6bcc37761`.
O registro tem ID 3 nesse perfil. Com `-undef:HB_CLP_UNDOC`,
o ramo correspondente sai do PPO e do C, e a unidade compila com
apenas `ALERT` e `HB_ALERT`. [Dados](results/observations.json) · [Consultas](README.md)

| Etapa | O que o Codex pode afirmar no perfil original |
| --- | --- |
| Registro | `ALERT` e `HB_ALERT` são FUNCTION públicas. `__NONOALERT` é PROCEDURE pública. `(_INITSTATICS00001)` é um registro sintético. |
| Ocorrência do PP | As três declarações explícitas consomem respectivamente as sequências 12, 257 e 606 na ação `Function` do parser oficial. |
| Origem física | As sequências correspondem a `Alert [758,763)`, `hb_Alert [2269,2277)` e `__NoNoAlert [4171,4182)` no mesmo PRG. As três cadeias são diretas. |
| Limite | O auxiliar de inicialização é criado sem `IdentName`. Seu registro pode ser consultado, com origem física desconhecida. |

## O que foi medido

| Unidade e perfil | Tentativas | Aceitos | Rejeitados | Sintéticos | Vínculo PP | Vínculo físico | Aceitos sem origem | Erros / itens no gabarito |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alert original | 4 | 4 | 0 | 1 | 3 | 3 | 1 | 0 / 3 |
| alert `-dHB_CLP_UNDOC` | 4 | 4 | 0 | 1 | 3 | 3 | 1 | 0 / 3 |
| alert `-undef:HB_CLP_UNDOC` | 2 | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 2 |
| tgetlist original | 33 | 33 | 0 | 1 | 32 | 1 | 32 | — |
| direct | 5 | 5 | 0 | 0 | 5 | 5 | 0 | 0 / 5 |
| translated | 2 | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 2 |
| translated, edição no PRG | 2 | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 2 |
| translated, edição no CH | 2 | 2 | 0 | 0 | 2 | 2 | 0 | 0 / 2 |
| duplicate, unidade inválida | 2 | 1 | 1 | 0 | 0 | 0 | 1 | 0 / 2 |
| option | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 0 / 1 |
| implicit, `-n-` | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 / 1 |
| implicit, `-n2` | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 / 1 |

O gabarito de coordenadas cobre 19 vínculos físicos nas fixtures e
nos perfis de alert. Os outros cinco itens conferem o resultado
nativo em duplicate, option e implicit. A cobertura de tgetlist
foi medida contra o fluxo nativo de PP. O arquivo não tem gabarito
independente para estimar a exatidão de suas origens. Em duplicate,
o único aceite ocorreu antes do erro E0002 na linha 4. O segundo
registro, uma tentativa de PROCEDURE recebida como `REPEATNAME`,
foi rejeitado. A, B, C e D retornaram 1 com o mesmo diagnóstico,
PPO presente, PPT vazio e C ausente. As contagens registram
o evento interno do primeiro aceite em uma unidade inválida.
A CLI recusa a unidade. [Gabarito](fixtures/gabarito.json) · [Diagnóstico e contagens](results/observations.json)

Todos os perfis tiveram paridade entre A, B, C e D em status, presença,
tamanho e SHA-256 de stdout, stderr, PPO, PPT e C, sem alterar os bytes
para comparar. B e C também coincidiram na ordem, tipo e bytes dos
retornos do PP, incluindo NULL, arquivos abertos e consultas de opções.
Em tgetlist a trilha lateral inteira variou nos marcadores diagnósticos
`reuse` do alocador do 03. O fluxo de identidades, intervalos e arestas
coincidiu após excluir somente essas marcas. Nenhuma exclusão foi
aplicada aos canais públicos ou aos retornos do PP. O controle D
repetiu o comportamento de A com o Bison disponível.
[Base e ligação](BASE.md) · [Medições](results/observations.json)

## Como o registro chega ao intervalo

`hb_compRegisterFunc` foi observado na entrada e em seus dois caminhos
de retorno, incluindo o símbolo efetivamente associado em caso de
sucesso. `hb_compFunctionAdd` recebeu a sequência já transportada pelo
parser e chamou o registro uma vez. O retorno nativo permaneceu o
mesmo. O compilador também cria o quadro inicial com
`HB_FUNF_FILE_DECL` quando aplicável. A construção do quadro aparece
em `function_adds` e não incrementa tentativas até que uma rotina
nativa de registro seja acionada. O controle `-n-` registra
o procedimento inicial de imediato e `-n2` mostra a promoção
via `hb_compStatmentStart`. A promoção por variável local também
foi instrumentada. O auxiliar de inicialização aparece separadamente
no ponto de associação de `hb_compAddInitFunc`.

Os campos de entrada, flags da função e escopo do símbolo são
gravados separadamente no instante observado. `STATIC` corresponde
a `HB_FS_STATIC` (2). Um símbolo público registrado também recebe
`HB_FS_LOCAL` (512), de modo que o escopo pode ser 513. Um símbolo
pré-existente de uma chamada pode acrescentar `HB_FS_USED` (8192).
A fixture `INIT PROCEDURE StartUp` preserva `STARTUP` como nome
recebido e `STARTUP$` como símbolo registrado. Os IDs de entrada e
de tentativa são contadores locais ao processo.
[Registro](registry.patch) · [Escopos oficiais](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbvmpub.h#L234-L249)

No build intacto, a fronteira do lexer com Bison descarta a identidade
da ocorrência textual. O valor de `IdentName` é uma string, que pode
estar internada ou vir de uma constante da produção. C recebe a sequência
como parâmetro de saída da própria chamada ao PP que forneceu o token.
O lexer entrega essa sequência na localização nativa do Bison.
A ação `Function` lê a localização de `IdentName` em `@2`, com
prova condicionada a uma única sequência. A localização acompanha os
shifts, lookahead e reduções do parser oficial. A fixture retornou
`sTeP` como token `STEP`, e o parser conservou a sequência 54.
A ação de `MIXED` usou sequência 13 quando a entrega mais recente já
era o `(` da sequência 14. Em `STATIC PROCEDURE After`, a sequência
38 de `PROCEDURE` foi consumida internamente pelo lexer.
[Lexer](lexer.patch) · [Gramática](parser.patch) · [Provas](results/observations.json)

As três chamadas de `MIXED`, incluindo a recursiva, tiveram o
mesmo nome no lexer e sequências 4, 24 e 44. Substituir em laboratório
o vínculo de declaração por cada vínculo de chamada falhou no
gabarito de sequência e intervalo. A primeira chamada tem até
a mesma grafia física `MiXeD` que a declaração. A evidência
usada pela consulta é a sequência transportada pelo parser.

## Controles de origem e perfis reais

A sequência 7 de `ARGNAME` tem a aresta de cópia do argumento
`name`, com raiz em `translated.prg [26,33)`. A sequência 16
de `LITNAME` tem a aresta literal com raiz em `names.ch
[96,103)`. As edições isoladas `ArgName → NewName` e
`LitName → AltName` mudaram o registro e o símbolo no C de A.
Em cada edição, os outros 20 retornos do PP e o outro registro
permaneceram iguais. O controle `-dDECLNAME=FromOption` teve
registro e sequência do PP confirmados, com raiz sem coordenada
física de arquivo. As provas dessas edições dizem respeito às
declarações medidas. [Controles](results/observations.json)

Os cinco includes efetivamente abertos em alert foram `box.ch`,
`color.ch`, `inkey.ch`, `setcurs.ch` e `hbgtinfo.ch`.
O build gera a tabela de regras padrão via `hbstdgen.ch`, que
inclui `hbsetup.ch` e carrega `HB_CLP_UNDOC`. A opção
`-dHB_CLP_UNDOC` repetiu os bytes do perfil original. O driver
aplica `-undef:HB_CLP_UNDOC` depois de instalar as regras e
remove o ramo. A remoção foi confirmada no PPO, no C e nos
registros. A ocorrência física de `hb_Alert` manteve o mesmo
intervalo e mudou de sequência entre os perfis.
[Regra do build](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/Makefile#L26-L27) · [Inicialização do PP](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c#L405-L426)

Em tgetlist, A repetiu os cinco canais públicos do Upstream 06.
B e C repetiram os 9.878 retornos de token, um NULL e a consulta
de `WARNINGLEVEL` com valor 0 em `hbclass.ch:118`. Houve 32
declarações explícitas com ocorrência do PP, inclusive nomes
emitidos por traduções como `HBGetList_ReadModal` na sequência
2733. Apenas `HBGETLIST` tem origem demonstrada, por três cópias
de marcadores a partir de `src/rtl/tgetlist.prg [2652,2661)`.
Nos outros 31 retornos o mecanismo herdado já devolve identidade
de proveniência zero. Essa é a primeira fronteira sem evidência
física nesses casos. O registro sintético restante segue um caminho
fora de `IdentName`. [Comparação e amostras](results/observations.json)

## Reprodução e limite da consulta

`experiments/upstream-intelligence/07-declarations/reproduce.sh`
produz duas rodadas em áreas vazias, compara os resultados publicados
e confere o checkout antes e depois, incluindo o build ignorado.
A [CLI](README.md) opera por unidade e perfil, com consulta por nome
registrado, ID ou intervalo de uma revisão de arquivo. Os
registros sintéticos cobertos são o quadro inicial registrado
ou promovido e o auxiliar do compilador medido. Outros caminhos,
como `ANNOUNCE` e registros do C inline, ficaram fora do recorte
de FUNCTION e PROCEDURE. O experimento cobre registros no instante
da associação do símbolo e não segue resolução de chamadas ou
as etapas posteriores de ligação. A inversa mede vínculos
demonstrados nesse recorte. As lacunas impedem interpretar uma
consulta como prova de inexistência global ou de segurança de
renomeação. [Repetição](results/repeat.json)

O menor próximo teste é uma fixture com um único nome de FUNCTION
formado por junção no PP. O teste isolaria o primeiro evento em
que a identidade desaparece e verificaria se os fragmentos
originais podem ser recuperados como intervalos separados.
Esse caso é compatível com o limite observado em tgetlist.

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
