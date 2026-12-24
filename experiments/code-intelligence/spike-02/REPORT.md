# Spike 02 · Auditoria arquitetural independente da AST Harbour

## 1. Resumo executivo

A infraestrutura experimental é uma base adequada para **consultas
semânticas de código compilável em perfis conhecidos**, desde que exponha
sua cobertura. Ela já resolve vínculos difíceis em rotinas, variáveis e
codeblocks e conhece origens físicas compartilhadas pelo pré-processador.
Como base única de refatoração, IDE e análise de projetos comerciais,
tem três lacunas fundamentais. A geração de código perde texto que a
ferramenta precisa editar, o sucesso da compilação é hoje a fronteira de
publicação de fatos e a tabela dinâmica da VM pode observar uma
renomeação aprovada pelo índice e pelo controle de HRB.

Recomendo manter PP e resolução nativa como autoridade para o perfil
compilado. Extrair fatos de ocorrência **antes da redução destrutiva**,
resolver depois de conhecer os escopos e as declarações e publicar a
proveniência como relação entre ocorrências, expansões, origens e destinos.
Sobre isso, oferecer snapshots e uma camada editorial tolerante a erros
com autoridade explícita. A prova P1 confirma a viabilidade de capturar
uma chamada antes de perdê-la em um caso. O Spike não demonstrou a
cobertura total de um frontend novo nem de um parser editorial.

Cinco resultados orientam a decisão.

1. O mesmo nome em `IIF(.T., 1, Worker())` aparece no fonte e no PPO.
   A sessão de rotinas perde a ocorrência e o índice SQLite a recupera
   por outra trilha com cobertura incompleta. O protótipo preservou sua
   origem sem alterar HRB, diagnósticos ou eventos anteriores (E1/P1).
2. Um CH compartilhado liga o mesmo intervalo a uma rotina pública e
   a outra estática. A prévia recusa corretamente a edição. Uma única
   invocação de comando também gera dois usos no mesmo intervalo (E3/E4/E7).
3. Sete estados inválidos produziram eventos parciais. Nenhum publicou o
   módulo ou permitiu consultar a geração antiga pela sessão (E5).
4. A renomeação de `Worker` passou por aplicação, revalidação de HRB e
   compilação. Para a mesma entrada, a saída passou de `42|42` para
   `42|missing`. O desfazimento restaurou `42|42` (E9).
5. O incremental coincidiu com análise completa nas 12 edições testadas
   e nas rodadas de escala. Inserir uma declaração independente deslocou
   o ID de uma variável existente. Reuso de snapshot e identidade durável
   são problemas distintos (E6/E10).

## 2. Ambiente e metodologia

**Declaração do operador.** GPT-6.2 Sol, reasoning effort Medium, speed
Standard, subagentes desabilitados. **Confirmado nesta sessão.** Uma sessão,
sem subagentes ou mudança de configuração. A identidade efetiva e a
velocidade do modelo não tiveram telemetria verificável aqui.

Linux x86-64, Intel Core i7-12700K, GCC 13.3.0, GNU Make 4.3, Python 3.12.3,
Bison 3.8.2 e M4 1.4.19. A/B/C foram exportados por `git archive`, em
árvores distintas. O build usou `HB_REBUILD_PARSER=yes
HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j6`. Controles convencionais
com `hbtest`, HRB em `-gh -q0 -w3` para a amostra diferencial, executáveis
via hbmk2 com GTSTD e PPO/PPT em `-p -p+`. Para os índices, o perfil vem
do comando real de hbmk2. Os ensaios usam Harbour padrão com a variação
explícita de `-D` em E11. As suítes exercitam também `-u`,
`-ks` e flags dos projetos.

**Evidência.** Fatos de leitura referenciam arquivo e linha da revisão C.
Experimentos verificam eventos, índices, diagnóstico, HRB ou execução
conforme a hipótese. Resultados do Spike 01 e do diário são históricos.
A matriz e o desenho proposto são avaliações de engenharia. O [protocolo](EXPERIMENTS.md)
fixa previsões e critérios. A [reprodução](README.md) liga fixtures,
script, JSON e controles. Os builds A/C foram paralelos. Os tempos de
build são evidência da execução e não estimativa comparativa do custo do
fork. Uma segunda rodada com `reproduce.sh` criou três novas árvores,
passou pelas mesmas suítes e produziu resultados estruturados idênticos
em E1–E12, P1, controles e consultas SQLite. As medições de latência e
memória foram mantidas como amostras da rodada de referência.

## 3. Revisões Git examinadas

| Papel | SHA | Procedência |
| --- | --- | --- |
| A · referencial histórico oficial e ancestral comum | `c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64` | Objeto presente no clone oficial. Também era `master` local e `origin/master` local do fork |
| B · controle oficial atual consultado na sessão | `4b1fbdf964b8520ccd3a03d710512e50df682f53` | `git ls-remote upstream refs/heads/master` e clone de `harbour/core` |
| C · checkout experimental de entrada | `d91a5b913ce46a6aa37274e9e31f2e374cfb1f02` | `experiment/spike-02-ast-audit` já existia e estava ativa |
| Ponta local do Spike 01 | `c9a86aab9d08917242833694c13d41adb768b670` | Pai imediato de C e origem da especificação versionada do Spike 01 |

A é ancestral de C por `git merge-base` e de B no clone oficial por
`merge-base --is-ancestor`. O master remoto do fork também apontava para A na consulta
`git ls-remote origin refs/heads/master` ao fim. Benchmarks usaram somente C versionado.
A edição local intencional de `AGENTS.md` foi lida e preservada byte a byte
(blob `aedc056ea9a4d3aa07d8102bf905c7e205056785`). O arquivo de entrada
chegou como `SPIKES-MAIN.md`. A especificação versionada só diferia pela
frase final, que foi preservada integralmente na cópia de destino antes de
criar o índice e a entrada `SPIKE-MAIN.md`. O SPEC do Spike 01 bate com
`git show c9a86aab9d:SPIKES.MD`. O AGENTS anterior foi lido em C e sua
orientação técnica recuperada em [DEVELOPMENT.md](../../../doc/ast/DEVELOPMENT.md).

## 4. Diferenças entre upstream e fork

A..B tem sete commits. As mudanças incluem trabalho em processos,
console e VM (inclusive correções nas rotas de macro, memvar e HRB),
sem alteração em `src/compiler`, `src/pp` ou `src/macro` nesse intervalo.
`src/vm/macro.c` difere nos dois lados por motivos independentes. B traz
correção upstream na manipulação de texto, C acrescenta diagnóstico
de função e mensagem sob `HB_MACRO_INDEX_TEST`.

A..C tem 112 commits. No recorte `src/compiler src/pp src/macro src/vm
include`, o diff tem 23 arquivos, 2.017 inserções e 158 exclusões. O
recorte não inclui `src/common/expropt2.c`, consumidores em `tests/ast`,
documentação, contribuições ou outros experimentos. O diff amplo também
contém contratos, diagnósticos e outras extensões. Portanto a contagem
não mede o tamanho da instrumentação AST. Alterações relevantes incluem
campos condicionais de origem em expressões e tokens, macros de
instrumentação nas ações da gramática, saída experimental de eventos e
a consulta observacional de símbolos. No convencional já existiam PP,
parser Bison, estruturas de expressão, memória de escopo, símbolos de
rotina, p-code, backends e VM. Os três executáveis passaram 5.033 testes
cada. O HRB de `app.prg` foi idêntico nos controles A, B e C e no
observador para esse perfil. A amostra não demonstra equivalência
integral do fork.

## 5. Inventário da infraestrutura experimental

| Componente e interface | Entradas, saídas e dependências | Invariante, testes e maturidade |
| --- | --- | --- |
| PP e posições físicas | `ppcore.c` e callback em [ppcomp.c:53](../../../src/compiler/ppcomp.c#L53). Tokens, arquivos, regra e expansão alimentam eventos `source`, `input`, `expand` e papéis. | IDs vivem na execução. Um intervalo pode ter vários destinos. E3/E4/E11/E12 e `check_pp_flow` dão controles. O observador não preserva o documento físico inteiro. |
| Reduções do parser | [native_syntax.py:10](../../../tests/ast/native_syntax.py#L10) insere observadores no C gerado. Espelha a pilha com terminais e reduções; [syntax_tree.py:61](../../../tests/ast/syntax_tree.py#L61) reconstrói formas na trilha de análise de traces. | Numeração e nomes dependem da gramática e do esqueleto. `check_native_syntax` e `classify_reductions` medem cobertura. Acoplamento alto, bom como instrumentação e oráculo de cobertura. |
| Expressões, vínculos e rotinas | [asthook.c](../../../src/compiler/asthook.c) recebe nós e slots do compilador e emite JSONL v7. Projeção de expressões em `hb_astExpr`; declarações, capturas e usos ligados a IDs e origens. | O stream tem `begin` e, no êxito, `commit`. `check_hooks`, `check_transactions` e E1/E2/E5/E10 verificam integridade. Grafia de código eliminado pode faltar ao consumidor. |
| Perfil e união de módulos | [hbp_profile.py:33](../../../tests/ast/hbp_profile.py#L33) lê `hbmk2 -traceonly -rebuild`; [routines.prg:1](../../../tests/ast/hooks/routines.prg#L1) liga slots a exportações e classificações. | Módulos e flags explícitos. Um perfil incompleto altera a resposta. Resolve estáticas com escopo local e retorna ambiguidade se mais de um export bate. Exige HBP confiável e uma invocação reconhecida de Harbour. |
| Sessão e cache de rotinas | [routine_preview.py:35](../../../tests/ast/routine_preview.py#L35) guarda conteúdo, fatos de unidade e ligações; [index_session.py:14](../../../tests/ast/index_session.py#L14) expõe JSONL `refresh`, `find`, `preview`. | Publicação conjunta da geração só após êxito, sessão serial. `check_session` e `check_index_scale` confrontam análise completa. Cópia da árvore e reconstrução da visão global fazem parte do refresh. |
| Trilha de projeto e SQLite | [project_symbols.py:99](../../../tests/ast/project_symbols.py#L99) agrega traces em vários perfis e usos textuais; [disk_index.py:52](../../../tests/ast/disk_index.py#L52) materializa consultas comprimidas. | O leitor valida o manifesto e rejeita índice obsoleto. `check_disk_index` e E1 reproduzem utilidade e distinção de cobertura frente à sessão v7. Há dois caminhos semânticos com respostas diferentes. |
| Classes, mensagens e contratos | [messages.py:55](../../../tests/ast/messages.py#L55) cruza registro de classes e receptores; [semantic_dependencies.py:9](../../../tests/ast/semantic_dependencies.py#L9) deriva interfaces, consumidores e resumos. `dispatch_analysis.py` e sondas de macro lidam com candidatos. | Provas dependem de fatos disponíveis da classe, do perfil e dos pontos de construção. `check_messages`, `check_dispatch` e `check_dependencies` são controles existentes. Análise de classes e cache semântico são protótipos separados da sessão de rotina. |
| Planejamento, validação e journal | [routine_preview.py:259](../../../tests/ast/routine_preview.py#L259) agrupa intervalos; [rename_transaction.py:50](../../../tests/ast/rename_transaction.py#L50) simula e compara HRBs; [rename_transaction.py:157](../../../tests/ast/rename_transaction.py#L157) aplica e recupera. | Revalida revisão e bytes. Atomicidade por arquivo. Controles exercitam falhas, undo, vínculos e execução. E9 delimita a garantia semântica do plano. |

## 6. Classificação das representações existentes

| Representação | Estado no Harbour e na extensão | Exemplo ou limite |
| --- | --- | --- |
| Fluxo de tokens | Nativo antes e depois do PP, consumido sob demanda. Observável em parte. | `TWICE Worker` vira duas ocorrências de `Worker` na entrada do lexer. |
| CST | Aproximação da sintaxe **expandida** derivada de shifts e reduções. | `FunIdentCall` tem a forma de chamada. Comandos físicos e ramos inativos podem estar ausentes. |
| Árvore sintática sem perda | Ausente. | A instrumentação não reconstitui comentários, grafia e espaçamento exatos, nem todas as diretivas. PPO é texto transformado. |
| AST | Expressões nativas transitórias em `HB_EXPR`, mais projeções parciais de formas e expressões em ferramentas. | Operadores, chamadas e blocos existem em pontos distintos, com destruição durante reduções e emissão. |
| Fluxo de eventos | Implementado para o protocolo experimental. | `declaration`, `routineUse` e `discardedBinding` referem-se a fases diferentes. |
| IR | p-code de VM, estruturado em funções e símbolos. | O slot de chamada estável no HRB local não descreve uma chamada eliminada. |
| HIR | Parcialmente simulável pela normalização de formas e fatos. | Falta a representação semântica completa do código escrito depois do PP e antes de otimizações. Para navegação, tabelas de ocorrência podem bastar. |
| Tabela de símbolos | Nativa no compilador e na VM. | `hb_compSymbolAdd`, escopos de função e a tabela dinâmica servem a propósitos diferentes. |
| Grafo de escopos | Implícito nas listas e em `pOwner`, parcialmente projetado em declarações e capturas. | `n` na rotina e no codeblock da E2. O grafo lexical persistente não é uma interface. |
| Grafo de vínculos | Parcial. | Declarado/ligado por unidade, rotinas entre módulos e classes por inferências delimitadas. |
| Modelo semântico | Parcial e distribuído por consumidores. | A sessão e o SQLite divergem sobre o ramo de IIF. |
| Mapa de origem | Parcial, com coordenadas, regra e contexto em eventos. | Um para muitos e muitos para um exigem relações, não apenas um intervalo por nó. |
| CFG | Implícito nos saltos e análises de p-code, derivável sob demanda para o executável. | Um CFG de fonte com arestas excepcionais e código eliminado precisaria de outra entrada. Adiável para navegação e rename lexical. |
| Grafo de chamadas | Parcial para chamadas, endereços e alguns envios por perfil. | E8 separa o símbolo da API de invocação do destino escolhido em runtime. |
| Índice de projeto | A sessão em memória e o protótipo SQLite existem. | Invalidação e critérios de cobertura diferentes. O teste E10 refuta usar ID local como ID entre commits. |

## 7. Pipeline real do compilador

```mermaid
flowchart LR
  F["PRG, CH e perfil"] --> P["Leitura, tokens, regras e includes"]
  P --> L["Lexer contextual do compilador"]
  L --> B["Bison e ações Harbour"]
  B --> E["HB_EXPR, listas de escopo e símbolos locais"]
  E --> R["Redução de expressões e geração de p-code"]
  R --> J["Finalização, frames, saltos e símbolos de rotina"]
  J --> C["Saída C"]
  J --> H["HRB"]
  J --> D["Dados de debug em p-code e tabelas"]
  C --> V["VM"]
  H --> V
  V --> M["Compilador de macro e despacho runtime"]
```

O fluxo tem realimentação. [hbmain.c:4404](../../../src/compiler/hbmain.c#L4404)
configura a compilação, [hbmain.c:4568](../../../src/compiler/hbmain.c#L4568)
invoca o parser e [complex.c:518](../../../src/compiler/complex.c#L518)
consome tokens de [ppcore.c:5883](../../../src/pp/ppcore.c#L5883).
O lexer interpreta palavras pelo contexto e consome tokens adicionais em
certas formas. Bison executa ações em cada redução relevante, cria
`HB_EXPR`, controla estruturas e pode reduzir ou emitir antes de terminar
a rotina. A ação de chamada identificada está em
[harbour.y:763](../../../src/compiler/harbour.y#L763). O tratamento por
mensagens de expressão inclui redução, emissão e descarte em
[hbexprb.c:931](../../../include/hbexprb.c#L931). `hb_compVariableFindInternal`
([hbmain.c:703](../../../src/compiler/hbmain.c#L703)) caminha pelas estruturas
de escopo, e o caminho convencional pode marcar uso e destacar uma captura.
Emissão de nomes de função cria ou procura slot
([hbmain.c:3267](../../../src/compiler/hbmain.c#L3267)). A resolução de escopo
final de símbolos de rotina sucede a leitura da função, e a união de
exportações de unidades é trabalho do consumidor de projeto.

[hbmain.c:2023](../../../src/compiler/hbmain.c#L2023) finaliza funções e
corrige saltos. [hbmain.c:1482](../../../src/compiler/hbmain.c#L1482) e
[hbmain.c:1807](../../../src/compiler/hbmain.c#L1807) otimizam p-code e
frames. `-b` preserva informação de debug, com emissão de linhas em
[hbmain.c:2637](../../../src/compiler/hbmain.c#L2637). A saída é selecionada
em [hbmain.c:4067](../../../src/compiler/hbmain.c#L4067) e serializada como
[C](../../../src/compiler/genc.c) ou [HRB](../../../src/compiler/genhrb.c#L134).
P-code e debug conservam dados úteis para execução e inspeção, com
perdas irreversíveis de texto e de referências eliminadas no frontend.

```mermaid
flowchart LR
  PP["PP: fonte, input, expand, papéis"] --> EV["JSONL v7"]
  LE["Lexer: origin e palavras contextuais"] --> GR["Gramática: origem no valor semântico"]
  GR --> ST["Sonda optativa: shift e redução"]
  GR --> EA["Expressões e papéis"]
  EA --> EV
  ST --> EV
  SC["Declarações, busca lexical e captura"] --> EV
  DC["Pontos de descarte selecionados"] --> EV
  EM["Símbolos emitidos e slots finais"] --> EV
  EV --> VS["Sessão, índice e prévia"]
  TR["Outra trilha: traces, formas e candidatos"] --> DB["Projeto e SQLite"]
```

A origem nasce nos tokens físicos e no callback
[ppcomp.c:53](../../../src/compiler/ppcomp.c#L53). A substituição atribui
ordem, regra, ancestral e contexto em [ppcore.c:4713](../../../src/pp/ppcore.c#L4713).
O observador de Bison espelha a pilha e coleta a redução depois da ação
do usuário, sem copiar o valor semântico inteiro. Declarações e vínculos
são observados em `hbmain.c`; o caminho em
[asthook.c:23](../../../src/compiler/asthook.c#L23) recebe o slot quando a
emissão o criou e exporta a tabela final em
[asthook.c:35](../../../src/compiler/asthook.c#L35).
A projeção de expressão ([asthook.c:295](../../../src/compiler/asthook.c#L295))
é parcial, inclusive por tipo e profundidade. Os IDs de entrada
cobrem arquivos abertos e o evento `commit` cobre a compilação aceita.
Nenhum desses eventos implica, sozinho, que todas as ocorrências escritas
foram indexadas.

## 8. Pré-processamento e proveniência

`#include` abre arquivos sob o estado da unidade e do perfil. E6
confirma dependência transitiva e `check_session` distingue ramo ativo de
inativo. `#define` substitui nomes ou padrões parametrizados.
`#command` e `#translate` aceitam abreviações conforme o modo de
comparação. A primeira família casa comandos, a segunda atua em
sequências de expressão. `#xcommand` e `#xtranslate` usam
correspondência de nome completo, exercitada com o padrão e a tradução
de E12. Macro parametrizada com duplicação e expansão aninhada preserva
dois derivados do mesmo argumento. As regras e a ordem pertencem ao PP
real, inclusive com includes transitivos e condições dependentes de
flags. `hb_pp_patternMatch` e `hb_pp_patternStuff` operam sobre padrões
e resultados em [ppcore.c:4088](../../../src/pp/ppcore.c#L4088) e
[ppcore.c:4471](../../../src/pp/ppcore.c#L4471).

Onde há posição disponível, o stream fornece local físico e da expansão.
O ID da regra pode apontar ao início do padrão físico. A cadeia
`parent` parte da expansão do token inicial de entrada. Ela é útil para
explicar substituições encadeadas e insuficiente como conjunto completo
de predecessores de cada token resultante. Literais da regra e capturas
podem ter origens distintas, uma concatenação pode combinar fragmentos,
stringificação muda o papel e tokens sintéticos podem carecer de origem
editável. `hb_pp_astText` preserva um papel de texto em alguns pontos.
A regra padrão pode ter origem 0. O tratamento específico de `NEXT`
fica na substituição e no lexer, exemplificando uma exceção necessária à
renomeação por coordenada e uma razão para dar nomes aos tipos de relação.

E3/E4/E11 demonstram que a chave de uma ocorrência expandida precisa de
unidade, perfil e posição ou identificador na expansão. A coordenada de
edição deve apontar a um ou mais intervalos físicos, e pode ser
compartilhada por usos que exigem edições incompatíveis. A indexação
de impacto precisa de arestas inversas para todos os consumidores
observados, incluindo papéis de texto, seletores e destinos externos.
Um grafo de derivação pode representar contribuição de fragmento,
cópia, stringificação, aplicação de regra, âncora sintética e relação de
include, com localização da regra e da invocação. Para edição, exigir
concordância dos consumidores conhecidos, declarar perfis ausentes e
exercitar a alteração em cópia. As partes artificialmente sintetizadas
podem oferecer navegação à invocação sem permitir escrita direta.

PPO explica o que chegou ao parser e PPT indica qual regra atuou,
mas os arquivos separados não carregam toda a identidade de saída.
A solução barata é conservar bytes e intervalos no editor, registrar
derivações seletivas no PP e materializar cadeias longas sob demanda.
Gravar todos os tokens de todos os headers em todos os módulos pode
multiplicar tempo e espaço. E5 com `hbclass.ch` gerou 5.389 eventos
`source` em um único erro. Esse valor mostra o volume da amostra,
sem quantificar o custo de um grafo completo.

## 9. Resolução semântica

| Categoria | Precisão no recorte | Limite para uso externo |
| --- | --- | --- |
| FUNCTION/PROCEDURE e variantes STATIC | Comprovada para slots e definições válidas na unidade. Entre módulos, `project`, `ambiguous`, `external` ou `deferred` conforme exportações e escopo. E7 testa homônimos. | Nomes eliminados podem carecer de slot. Um símbolo externo pode vir do linker, da VM, de HRB ou de extensão. |
| LOCAL, STATIC e parâmetros de assinatura | Vínculo lexical observado. Escopo local a rotina, módulo ou bloco conforme declaração. | Ordem de declaração afeta ID. Variável descartada só é coberta nos pontos instrumentados. |
| Codeblocks | Dono e escopo nativos, captura comprovada em E2. Sombreamento cobre o recorte das suítes. | Blocos abandonados, parâmetros perdidos no descarte e conversão em macro exigem evidência separada. |
| PRIVATE, PUBLIC, PARAMETERS e MEMVAR | Declaração e categoria pelo compilador onde disponíveis. O nome resolvido durante execução depende da tabela de memvars e da cadeia de chamadas. | `PARAMETERS` tem comportamento de memvar da rotina, distinto dos parâmetros lexicais da assinatura. Política experimental pode diagnosticar formas dinâmicas, sem fechar o universo de usos. |
| FIELD e ALIAS | Categoria e alias explícitos podem ser constatados. | Área ativa, esquema e campos efetivos dependem de runtime. `FIELD->` ou alias computado não define vínculo fechado a um campo de banco. |
| Classes, métodos e herança | Comandos expandem a registros e funções. Relações conhecidas de registro e herança estreitam candidatos. | Seletor, receptor e fallback podem depender de runtime. O nome do método pode aparecer como literal, stringificação ou símbolo múltiplo. Veja [messages.py:129](../../../tests/ast/messages.py#L129) e [classes.c:526](../../../src/vm/classes.c#L526). |
| Macros dinâmicas, EVAL e indiretas | Forma sintática, candidatas de literais e alguns padrões são recuperáveis. O destino depende de texto, codeblock, dados ou registro. | [macro.c:798](../../../src/vm/macro.c#L798) compila texto em runtime. E8 varia o argumento e E9 observa a tabela dinâmica. Um trace de execução demonstra um caminho. |
| Funções externas, C e HB_FUNC | A identidade do export C pode ser comprovada com TU, macro e tabela de registro. | `HB_FUNC` expande `HB_FUN_*`, `HB_FUNC_STATIC` tem escopo de C e `HB_FUNC_TRANSLATE` representa encaminhamento ([hbdefs.h:1671](../../../include/hbdefs.h#L1671)). CDB e perfil de link são necessários para provar disponibilidade. |
| Geração por CH | Destino comprovado para uma expansão ligada em um perfil que foi analisado. | Perfil diferente ou CH compartilhado altera o vínculo conservando o intervalo físico (E3/E11). |

A distinção atual de estado de ligação é útil. Faltam dimensões
ortogonais para fase (ocorrência escrita ou executável), atualidade do
snapshot, perfil, completude do corpus, e razão de incerteza.
Um diagnóstico de resultado precisa permitir «um candidato encontrado»,
«mais de um possível», «alvo provado no perfil» e «sem resolução por
dependência de runtime». O caso `Worker` dinâmico mostra por que deixar
um alvo vazio e responder um conjunto vazio de referências comunicam
coisas diferentes. Na VM, [eval.c:400](../../../src/vm/eval.c#L400),
[dynsym.c:709](../../../src/vm/dynsym.c#L709) e
[hvm.c:6198](../../../src/vm/hvm.c#L6198) materializam as fronteiras de
chamadas e mensagens. Para C o Spike 01 já achou falso positivo em
invólucro de macro e perda de cobertura em ramo inativo.

## 10. Otimizações e perda de informação

Em [expropt2.c:1989](../../../src/common/expropt2.c#L1989), IIF constante
descarta um ramo. A redução de indexação de array literal descarta
elementos em [hbexprb.c:1362](../../../include/hbexprb.c#L1362). Os hooks
criados nesses pontos percorrem operandos de valor, consultam o escopo
com `fObserve` e emitem `discardedBinding` para variáveis sem marcar
uso, criar slot ou forçar captura. Isso é uma boa decisão local. A
seção 101 de [identity.md](../../../doc/ast/identity.md#L3108) contém o
resultado histórico de W0003, ausência de slot artificial e HRB igual.
`check_transactions` repetiu esses controles e os casos de origem
compartilhada e sombreamento. A declaração na E2 tem símbolo 2 e o
vínculo executável refere-se ao mesmo símbolo com slot −1.

Há pelo menos quatro fronteiras distintas. Reduções aritméticas e de
funções intrínsecas simplificam nós durante a geração. `.AND.` e
`.OR.` aplicam redução, com short-circuit dependente de semântica e
perfil ([expropt2.c:1812](../../../src/common/expropt2.c#L1812) e
[expropt2.c:1885](../../../src/common/expropt2.c#L1885)). Descartar um
codeblock inteiro pode apagar seu inventário lexical e seus locais.
A simplificação do p-code e o ajuste de saltos podem apagar caminho
alcançável apenas no fluxo anterior ou bytes de bloco inalcançável.
Uma variável sem uso pode continuar declarada e diagnosticada enquanto
um uso escrito sumiu. A auditoria reproduziu IIF, array via suíte e
captura. Para constantes aritméticas, short-circuit e eliminação de
código inalcançável a cobertura deste relatório é leitura de código.
Não há medida completa de quais referências desaparecem em cada forma.

E1 e o diário confirmam que adicionar recuperação a cada redutor deixa
famílias abertas. P1 registra uma chamada com nome estático no
construtor e recupera a coordenada de `Worker` na linha 23, sem alterar
saída ou slots. A prova identifica a ocorrência. O destino em módulo
externo ou de rotina estática ainda exige cruzar declarações finais e
regras de escopo. Uma trilha pré-redução por ocorrência tem custo e
possível duplicação de estruturas. Vale testar uma emissão seletiva
antes de financiar uma HIR ampla ou uma cópia de toda a árvore.

## 11. Código incompleto e recuperação

A gramática dispõe de sincronização `error Crlf` e `yyerrok` em
[harbour.y:304](../../../src/compiler/harbour.y#L304). Em E5, cabeçalho
de função incompleto, IF sem ENDIF, parêntese, argumento, include
ausente, macro malformada e classe sem fechamento produziram diagnósticos
de PP ou compilador. Houve posições de origem depois do ponto de erro em
vários casos, com até expressões, vínculos e chamadas provisórias. Não
houve inventário final de rotinas nos sete estados. A sessão retém o
cache anterior internamente, marca `ready=false`, não incrementa a
geração e rejeita a consulta anterior; restaurar o texto restabelece um
estado igual à análise completa. `check_session` confirmou falha tardia
em projeto multiunidade. Isso torna a sessão conservadora e interrompe
navegação em módulos independentes quando um erro afeta a publicação.

A camada editorial deveria publicar posições, contornos e erros da
revisão do buffer, conservar resultados semânticos anteriores com rótulo
de versão e recalcular unidades independentes quando sua dependência
e perfil estiverem provados. Uma busca pode incluir fatos obsoletos
rotulados, usando a posição remapeada somente com evidência. Refatoração
precisa da versão atual validada. Sincronizar em fim de linha, início de
rotina, diretivas e delimitadores pode recuperar navegação sem decidir o
significado de um comando de CH incompleto. A utilidade e os falsos
contornos de uma segunda representação ainda precisam ser medidos.
A sonda atual estabelece o defeito editorial e o limite da recuperação
atual.

## 12. Incrementalidade e desempenho

`ScanCache.begin` usa perfil, inventário de arquivos, binários e ambiente;
`load` usa hashes dos inputs observados e invalida usos de relógio.
Alterar inventário e perfil pode forçar descarte amplo. `scan` recompila
unidades sujas, calcula exportações que mudaram, revalida consumidores do
nome e monta a visão inteira. A cópia por refresh e a redescoberta de
perfil são custos globais mesmo quando nenhuma unidade é recompilada.
Substituir um include transitivo em E6 recompilou dois consumidores e
não a unidade de serviço. O controle independente chamava novamente o
compilador para cada unidade com caches vazios. A suíte de escala fez
o mesmo depois de cada mutação do cenário sintético e comparou snapshots
alternados de 42 módulos XHB após adicionar ou remover um export. Nenhum
dos dois testes substitui análise diferencial contra outro motor semântico.

O processo de sessão aceita uma solicitação por vez. O cache anterior
é reaproveitado após recuperação, por publicação em estágio. A
revogação de leitura durante falha é explícita. A persistência SQLite
verifica manifesto por consulta e substitui o arquivo inteiro ao
publicar. `check_disk_index`, `check_recovery` e `check_dependencies`
exercitaram invalidação e transações das suas respectivas trilhas.
Inclusão/remoção de módulos muda o perfil e renumera slots de projeto.
A inclusão/remoção de exportações foi medida. A composição de
múltiplos projetos, a remoção de módulo em serviço concorrente, crash
distribuído, inclusão via symlinks e flags arbitrárias não receberam
ensaio específico. Identidade estável demanda tratamento próprio,
como provado em E10.

| Ensaio | n | Mediana (ms) | Q1–Q3 (ms) |
| --- | ---: | ---: | ---: |
| Construção do observador e consumidor | 1 | 2067,29 | — |
| Primeiro refresh, 3 módulos | 9 | 12,95 | 12,44–13,42 |
| Análise fria após preparo, 3 módulos | 12 | 12,10 | 11,13–12,76 |
| Atualização de um PRG | 6 | 13,11 | 12,93–13,26 |
| Atualização de CH transitivo, dois consumidores | 6 | 13,16 | 11,99–15,73 |
| Consulta de ocorrências na sessão | 100 | 0,00029 | 0,00029–0,00031 |
| Prévia fria em um PRG pequeno | 8 | 15,04 | 14,02–17,87 |

Na sonda mínima, o RSS máximo do processo Python foi de 33.624 KiB.
Os streams compactados de rotinas e exportações dos três módulos
somaram 5.407 bytes. A trilha SQLite separada ocupou 20.480 bytes.
A consulta única levou 2,094 ms incluindo validação do manifesto.
A consulta quente da tabela mede a função da sessão em memória sem
serialização ou transporte.

Nas suítes reaproveitadas, 200 refreshes sintéticos de 12 módulos tiveram
mediana de 11,36 ms (mistura PRG/CH). Em XHB, 42 módulos, análise inicial
de 1.281,3 ms e mediana de 44,53 ms em 200 mutações de um módulo, com
RSS amostrado de 93.376 KiB no fim. No HTTP, uma inicialização de 196,58 ms,
1.000 buscas com mediana de 0,0029 ms incluindo serialização local,
seis refreshes sem edição a 12,6865 ms e seis prévias a 111,754 ms.

Na trilha persistente, `check_disk_index` materializou 598.016 bytes
(hbtip, 18 módulos) e 1.224.704 bytes (XHB, 42). Nove buscas com
validação por projeto deram medianas de 2,010 e 2,609 ms. Um processo
novo medido por projeto levou 44,28 e 46,46 ms. Em
`check_dependencies`, hbtip teve 1.683.456 bytes na base semântica inicial.
Uma edição de corpo afetou 1 de 18 unidades e 5 linhas materializadas, com
186,04 ms na fase incremental e 2.612,67 ms no controle completo,
comparando 1.838 entradas. São caminhos e amostras distintos. O RSS da
sessão não inclui a memória de todos os subprocessos ao mesmo tempo. Medianas em projetos
conhecidos não dão percentis de latência em aplicações comerciais.

## 13. Experimentos e resultados

| Caso | Evidência reproduzida |
| --- | --- |
| E1 · Chamada eliminada | `app.prg:23` contém `Worker()`; A/B/C mostram a chamada no PPO. Linha ausente na sessão de rotinas, presente como referência na trilha SQLite marcada `incomplete`. Isso discrimina coleta por formas e por emissão. |
| E2 · Captura | Local `n` e captura compartilham símbolo 2, captura com slot −1. Eval imprime 8 nos três controles. |
| E3 · Origem compartilhada | `leaf.ch:1` liga a `service.prg/Worker` e `other.prg/Worker`; plano `shared-origin`. |
| E4 · Expansão múltipla | `TWICE Worker` gera duas chamadas `Worker()` em PPO com a mesma posição da captura e dois registros de uso. |
| E5 · Código incompleto | Sete rejeições, dados parciais, nenhum commit, todas as consultas à geração anterior recusadas. Recuperação conferida com análise completa. |
| E6 · Include transitivo | Seis mudanças na folha, seis num PRG. Recompilam dois e um módulos, respectivamente. Estados iguais com cache frio. |
| E7 · Homônimos | A pública imprime `w`; a estática do módulo imprime `s`. Dois destinos permanecem distintos no índice. |
| E8 · Dinâmica | Escolher `Worker` ou `Spare` na ativação muda a última saída para `w` ou `p`. A chamada a `hb_ExecFromArray` é visível e o índice de rotina não prova o destino escolhido. |
| E9 · Validação e runtime | Prévia de duas edições, validação de HRB, apply e undo passaram. Entrada `Worker` produz `42\|42`, `42\|missing`, `42\|42`. |
| E10 · Identidade | Declaração independente antes de Main desloca `N` de 2 a 3. Captura acompanha o novo ID. |
| E11 · Perfil | Mesmo intervalo de `profile.ch` aponta à rotina pública externa sem `-DOWN_WORKER` e à estática local com a flag. |
| E12 · Famílias de regras | A/B/C expandem `SHOW APPLY(2)` e `LONG`, aplicam os nomes completos das variantes X e preservam a chamada `EXAC( 5 )` e o identificador `EXAC` sem aplicar as variantes X abreviadas. |
| P1 · Emissão antecipada | Novo evento de origem no construtor de chamada, observado onde o slot não existe. HRB, diagnósticos e sequência original de eventos iguais. Sem resolução tardia implementada neste protótipo. |

Os novos casos E9–E12 não foram recuperados do diário. O caso IIF de E1
parte da lacuna da seção 101 e a compara também com a trilha SQLite e o
protótipo. O output integral da execução, o diff de E9 e os intervalos
das sondas estão em [cases.json](results/cases.json).

## 14. Literatura e arquiteturas de referência

- **Clang.** SourceManager distingue spelling e expansion e preserva
  contexto de include. Para Harbour, acrescentar dependências de múltiplas
  capturas e papéis de edição. O índice do clangd combina arquivo aberto
  com fundo indexado por comando de compilação, precedente para perfil
  explícito e cobertura diferente por snapshot.
  [Clang Internals Manual](https://clang.llvm.org/docs/InternalsManual.html)
  · [clangd Index](https://clangd.llvm.org/design/indexing)
- **Roslyn.** Tokens ausentes, entrada ignorada, trivia e snapshots
  imutáveis preservam o texto e permitem trabalhar em código inválido.
  Em Harbour o alcance de uma estrutura física é menor quando o PP
  inventa cabeçalhos, métodos e delimitadores.
  [Roslyn syntax model](https://learn.microsoft.com/en-us/dotnet/csharp/roslyn-sdk/work-with-syntax)
- **rust-analyzer e Rowan.** Parser com eventos e árvore tolerante por
  arquivo, análise semântica separada e consultas incrementais sob demanda.
  Para uma equipe pequena, começar com fronteiras de invalidação simples
  e medir a necessidade de um motor geral.
  [Arquitetura](https://rust-analyzer.github.io/book/contributing/architecture.html)
  · [Modelo de sintaxe](https://rust-analyzer.github.io/book/contributing/syntax.html)
- **Tree-sitter.** Reparse com edição e árvore anterior. Pode servir para
  contorno editorial se uma gramática pequena sobreviver a casos reais.
  A expansão contextual e a autoridade semântica continuam com o
  Harbour no desenho recomendado.
  [Advanced Parsing](https://tree-sitter.github.io/tree-sitter/using-parsers/3-advanced-parsing.html)
- **Bison.** A recuperação desloca o token de erro e descarta estados/
  tokens até sincronizar. Isso explica por que o trace de reduções de
  entradas inválidas não equivale a uma representação editorial completa.
  [Manual Bison, Error Recovery](https://www.gnu.org/software/bison/manual/bison.pdf#page=139)
- **SCIP.** Documentos, símbolos e ocorrências fornecem um formato de
  exportação. Regras e incertezas de proveniência específicas de Harbour
  podem exigir evidência fora desse formato.
  [Schema SCIP](https://github.com/scip-code/scip/blob/main/scip.proto)
- **APerricone e xHarbour.** A extensão consultada disponibiliza
  navegação e validação, com servidor e opções de include/compilador.
  O fork xHarbour é um controle de linguagem aparentada, com gramática
  e runtime próprios. Nenhum foi validado como oráculo de vínculos
  Harbour nesta auditoria.
  [harbourCodeExtension](https://github.com/APerricone/harbourCodeExtension)
  · [xHarbour](https://github.com/xHarbour-org/xharbour)

As referências sustentam escolhas de mecanismo. A evidência medida
sobre Harbour vem dos casos e suítes desta revisão. Não foi feita
comparação prática com Roslyn, rust-analyzer nem Tree-sitter.

## 15. Comparação das alternativas

A · instrumentação atual. B · frontend nativo ampliado, com fatos pré-redução
e sem uma representação editorial complementar. C · parser e semântica
independentes. D · árvore física editorial ampla combinada com o
frontend nativo atual. E · frontend nativo com contrato seletivo de
ocorrências e proveniência, contorno físico progressivo e snapshots
versionados. E é uma arquitetura híbrida em etapas. Sua diferença
prática de D está no investimento inicial e na correção da perda
pré-redução, que uma árvore física por si só não resolve.

| Critério | A · Hooks atuais | B · Nativo ampliado | C · Independente | D · Árvore complementar | E · Contrato seletivo |
| --- | --- | --- | --- | --- | --- |
| Fidelidade à linguagem | Alta no recorte compilado; cobertura desigual de eventos | Alta pela mesma gramática | Exige suíte diferencial e manutenção de dialetos | Alta quando usa fatos nativos; divergência na visão física | Nativa nos vínculos; contorno só quando verificável |
| Fidelidade ao PP | PP real, mapa parcial | PP real com possibilidade de relações mais completas | Precisa compartilhar PP ou reproduzir regras e perfis | PP real na camada semântica | PP real e derivação seletiva por ocorrência |
| Fonte original | Coordenadas parciais | Pode armazenar bytes e spans; parser continua pós-PP | Pode ser lossless desde o início | Árvore física preserva bytes se projetada para isso | Buffer, tokens/interv. e cobertura explícita; CST lossless adiável |
| Resolução | Vínculos emitidos e heurísticas fragmentadas | Pode resolver fatos pré-redução com tabelas nativas | Manutenção de escopos, perfis e runtime fronteiriço | Boa se a junção casar as duas vistas | Vínculos tipados e concorrentes, origem explícita, semântica nativa por perfil |
| Refatoração | Forte no recorte exercitado, falsa segurança em E9 | Melhora cobertura de ocorrências, ainda precisa validar impacto | Possível com oráculo externo e corpus forte | Boa manipulação física, ainda depende da cobertura semântica | Recusa por evidência, inclui consumidores e declara escopo de garantia |
| Código incompleto | Publicação bloqueada | Recuperação do compilador pode evoluir a custo de gramática | Objetivo natural | Favorecido pela camada editorial | Contorno atual e fatos anteriores rotulados, expansão gradual |
| Incrementalidade | Unidade e invalidação de dependências; cópia global | Pode manter a unidade como limite inicial | Pode adotar reparse fino já na partida | Dois ciclos de invalidação e união | Unidade/arquivo primeiro, atualização fina depois de medir |
| Desempenho | Medido no recorte da seção 12 | Captura antes da redução tem custo a medir | Reparse potencialmente barato, semântica duplicada a medir | Concorrem duas representações e cruzamentos | Eventos seletivos e cache; P1 não mede custo global |
| Compatibilidade upstream | Patches e macros experimentais na árvore | Risco se expuser ABI extensa ou nos caminhos comuns | Core intacto, divergência semântica no analisador | Uso de frontend existente reduz reimplementação | Patch pequeno com contrato independente; proposta ainda não negociada |
| Dependência Bison | Sonda textual depende do esqueleto, resolução usa a gramática | Parser nativo continua Bison, contrato pode ser independente | Opcional | Camada física pode usar outro motor | Bison só no nativo e em diagnósticos internos da sonda |
| Complexidade de implementação | Curto prazo baixo, cresce por casos de perda | Média/alta, especialmente ações e escopos | Alta para cobertura real | Alta se a segunda gramática for ampla | Média por estágios e interfaces limitadas |
| Manutenção | Dois caminhos de índice e ajustes por ponto de descarte | Moderada se preservar semântica do convencional | Alta por acompanhar cada mudança do Harbour | Moderada/alta pelas duas vistas e reconciliação | Menor que duas semânticas; custo de versionar contrato e perfis |
| Portabilidade | Sondas atuais Linux/GCC | Core é portátil; integração precisa testar flags e builds | Depende da biblioteca e integração com builds | Depende dos dois conjuntos | JSONL/CLI portáveis em princípio; Windows e macOS a validar |
| Extensibilidade | Boa em protótipos, schema interno flutua | Boa se componentes receberem fatos estáveis | Alta para sintaxe, com dívida de semântica | Boa para IDE e edits estruturais | Novos fatos e consumidores sem aumentar promessa de cobertura |
| IDE | Útil em código salvo compilável | Melhor no válido, lacunas de buffer | Boa superfície editorial | Melhor foco em experiência editorial se validada | Incremental por arquivo e geração, limitações de editor mensuráveis |
| Agentes de IA | Evidência útil no CLI, lacunas pouco explícitas | Boa se houver API local e prova de origem | Navegação inicial boa com autoridade semântica a medir | Ampla visão física e semântica | Respostas compactas com evidência, versão e motivos de incerteza |
| Equipe pequena | Mantém o valor disponível com dívida crescente | Viável se o contrato for seletivo | Custo alto de reproduzir linguagem e PP | Viável se o editor tiver demanda e equipe | Migração gradual, com possibilidade de parar após resolver o núcleo |

A recebeu os testes de referência. O ensaio P1 verifica um mecanismo
de B/E. A cobertura e o desempenho de B, C, D e E completos são avaliações
qualitativas. A segurança semântica de uma transformação para todos os
ambientes possíveis não decorre de nenhuma das alternativas.

## 16. Auditoria por componente

| Componente | Decisão e evidência | Migração, custo, risco e condição de revisão |
| --- | --- | --- |
| PP oficial como fonte por perfil | **Manter.** E3/E4/E11/E12 mostram quanto contexto ele resolve. | Instrumentar leituras seletivas, com comparação de PPO/PPT e sem alterar ordem de expansão. Rever se um PP externo compartilhar a mesma implementação e passar o diferencial. |
| Origem física e uso de roles | **Evoluir significativamente.** Colapsar para um intervalo perde multiplicidade e texto sintético. | Adicionar IDs de ocorrência e arestas tipadas compatíveis com v7. Custo médio e risco de volume. Manter a projeção simples se cobrir os casos e o grafo amplo exceder o orçamento. |
| IDs da compilação | **Manter com pequenas correções de contrato.** E10 limita a identidade à execução. | Nomear âmbito no schema, usar uma identidade do snapshot no consumidor e testar ancoragem entre revisões só onde necessária. Rever chaves duráveis após testes de movimento e renomeação. |
| Espelho do esqueleto Bison | **Manter como sonda**, **redesenhar** seu papel em produto. 460/656 reduções e dependência textual. | Preservar classificação de cobertura. Interface de produção nas ações e construtores estáveis. Se cobertura diferencial se mantiver com custo baixo em duas versões, conservar o observador para instrumentação de pesquisa. |
| Hooks de emissão e `discardedBinding` | **Manter em transição, evoluir significativamente.** E1 perde rotina, E2 dá vínculo bom, seção 101 preserva avisos e slots. | Criar fatos pré-redução e resolvê-los em fase apropriada, manter hooks de emissão como verificação de efeito. Custo médio/alto de mapear contextos; preferir remendos locais se a nova trilha degradar cobertura ou paridade. |
| Sessão e persistência | **Evoluir significativamente.** E5 interrompe leitura; E6 passa diferencial; SQLite e sessão divergem em E1. | Unificar o contrato de fatos, publicar por unidade com geração consistente, e manter resultado SQLite como adaptador até paridade. Evitar IDs temporários como chaves de revalidação. Investigar escala sob carga antes de substituir o armazenamento. |
| Perfil HBP | **Manter com pequenas correções.** E11 dá sentido às divergências da mesma origem. | Explicitar ambiente, raiz, include search order, compilador e perfil de link. Ampliar parser do comando apenas com fixtures de builds reais. |
| Classes e dinâmica | **Investigar antes de decidir** sobre o motor de análise. E9 refuta garantia global e os testes de classe exercitam casos úteis. | Preservar evidência de registro, herança e receptores e publicar candidatos marcados. Traces optativos de aplicação em amostras próprias; perfil runtime observado é evidência localizada. |
| Prévia, transação e recuperação | **Manter a transação e redesenhar a promessa.** E3 recusa conflito corretamente; E9 muda comportamento sem sinal no HRB normalizado. | Emitir cobertura e consequências externas, permitir decisão informada por símbolo/perfil, testar mudanças de nome como valores observáveis. Custo médio de UX e contratos. Só oferecer garantia mais ampla em projeto com fronteiras contratadas e testes adequados. |

As melhores escolhas que já existem são usar o PP verdadeiro para
expansões reais, vincular captura à declaração nativa, confirmar
homônimos entre módulos, testar origens compartilhadas, comparar análise
incremental com análise fria e validar a aplicação física com journal
e desfazimento. São ativos reutilizáveis mesmo se a representação
editorial for substituída.

## 17. Arquitetura recomendada

Partindo do master oficial, escolheria **E**. Começaria por um wrapper
local que captura o comando de unidade, invoca compiler/PP e publica
diagnósticos e caminhos. Acrescentaria ao core uma interface optativa e
versionada de fatos, com semântica sem efeito sobre geração. Ela registra
ocorrência antes de cada fronteira que pode destruir identidade, consulta
resolução lexical em escopo disponível, e liga rotinas quando conhece
declarações e links de projeto. O gerador mantém seu p-code e seus
símbolos. Cada ocorrência pode ter estado de emissão distinto do estado
de vínculo.

No armazenamento externo, chaves de snapshot incluem conteúdo, unidade,
perfil e revisão da ferramenta. Identidade de declaração no snapshot
inclui dono, classe de símbolo e âncora. Correspondência entre snapshots
é uma operação com evidência e pode falhar. Identidade pública de
projeto inclui fronteira de link ou namespace de projeto. O mapa inverso
de intervalos físicos relaciona um CH aos consumidores por perfil.
Grafo de proveniência, candidatos dinâmicos e dependências são acessíveis
para inspeção, seleção de testes e prévia. O cliente solicita o mínimo
de evidência de que precisa.

```mermaid
flowchart LR
  S["Snapshot físico, revisão e perfil"] --> O["Contornos, tokens e diagnósticos editoriais"]
  S --> P["PP e frontend Harbour"]
  P --> N["Ocorrências pré-redução e proveniência"]
  P --> B["Símbolos resolvidos e evidência de emissão"]
  N --> I["Índice por unidade, perfil e geração"]
  B --> I
  O --> Q["CLI local e IDE"]
  I --> Q
  I --> R["Prévia, testes e journal"]
  C["clangd ou Clang AST por TU"] --> Q
  R --> S
```

Bytes, contorno e diagnósticos editoriais podem viver inteiramente fora
do core. Descoberta de perfil, índice, CLI, LSP e transações também.
A extração confiável de vínculos antes das reduções e a proveniência
completa exigem alterações no PP/frontend ou uma interface nativa
equivalente. Se o upstream preferir evitar ABI pública, um fluxo optativo
de versões explicitamente suportadas é suficiente para prototipar.
PPO, debug e artifact HRB permitem uma primeira versão externa
de menor cobertura. Evitaria inicialmente CFG global, motor de banco
de grafos, parser independente integral e API MCP. Análise de fluxo
para alvos dinâmicos e árvore completa entram quando o corpus demonstrar
benefício.

## 18. Estratégia de migração

1. Fixar o corpus diferencial com os casos novos e as suítes existentes,
   publicando limites por perfil, fase da referência e atualidade.
   Alinhar nomenclatura de posições e respostas dos dois índices.
2. Prototipar `occurrence` nativo anterior à perda em chamadas estáticas
   e nomes de variáveis. Ligar rotinas depois, registrar escopo e emissão
   separadamente. Exigir paridade de HRB, avisos e compilador convencional
   nos recortes de controle.
3. Acrescentar arestas selecionadas de captura, regra, saída e posição
   física. Calcular impacto por origem e perfil, começando por comandos
   duplicados, includes transitivos, casos de texto/seletor e origem
   sintética. Migrar prévias somente depois de concordância diferencial
   ou de diferenças novas justificadas pelo fonte.
4. Reutilizar a sessão, o cache por unidade e a escrita transacional.
   Versionar fatos e separar `ready` por unidade/perfil e geração
   global publicada. Provar que uma falha em módulo dependente não
   publica vínculo misto, que uma mudança de flag invalida corretamente
   e que undo restaura tanto bytes quanto índice.
5. Oferecer contorno editorial leve com fonte incompleta. Comparar
   recuperação do Harbour, contorno lexical e gramática complementar.
   Adotar uma árvore mais rica onde os traços de edição justificarem
   precisão e custo. Manter a semântica dinâmica como evidência e
   incerteza, com contratos locais onde o projeto os forneça.

## 19. Aplicação à inteligência de código do Codex

| Operação | Fonte e precisão | Incrementalidade, custo e integração |
| --- | --- | --- |
| `find_definition`, `resolve_symbol` | Declaração, perfil, escopo/slot e candidatos. Alta para locais e rotinas do perfil válido; parcial para externo e mensagem dinâmica. | Cache por unidade e rebinding de exports. Custo baixo/médio com o índice. Compilar fonte para atualizar, sem executar a aplicação. |
| `find_references`, `explain_binding` | Ocorrência física/expandida, dono, alvo, estado e razão. Incluir resultados incompletos, eliminados e atuais sob filtros. | Inversão do índice, custo médio para contrato comum. Atualização requer compilador; clangd só para o trecho C. |
| `find_callers`, `find_callees` | Aresta de chamada estática, endereço e candidatos de despacho. Separar efeitos observados em execução e chamadas escritas sem emissão. | Invalidação por export e sumário em módulo mudado. Custo médio. Runtime só para confirmar caminho dinâmico; clangd para C por perfil. |
| `resolve_hb_func` | Expansão `HB_FUNC*`, TU, export, tabela de símbolos e perfil de link. | clangd e consulta de AST Clang por TU; correlação incremental com HBP/CDB. Custo médio. Execução só para confirmar registro ou resolução dinâmica. |
| `resolve_command`, `trace_macro_expansion`, `get_source_origin` | PP/PPO/PPT e arestas do PP, unidade, perfil, regra e origem. Prova para o caso ativo com dados registrados. | Cache por include e perfil. Custo baixo para consulta já observada, médio/alto para proveniência completa. Compilador/PP local; sem clangd para CH Harbour. |
| `resolve_rdd_method` | Tipo `RDDFUNCS`, inicializador de TU, herança e registro. Destino estático de slot verificável. Driver ativo exige contexto. | CDB e Clang AST; clangd para navegação. Custo médio, atualização por TU. Executar Harbour só se a pergunta for sobre seleção real. |
| `resolve_opcode` | Identificador de opcode, ponto de emissão e `switch` da VM; ligações de build e variantes VM. | Uma tabela local por revisão/perfil, custo baixo/médio. clangd para referências em C. Para provar execução, instrumentar caso controlado. |
| `analyze_impact`, `find_related_tests` | Vínculos inversos, includes, perfis e rastros de suíte. Testes por dependência e fatos observados são candidatos. | Custo médio/alto conforme cobertura e integração com C. Executar os testes escolhidos fecha o controle comportamental do recorte. |

A primeira interface deve aceitar raiz explícita, revisão/manifesto,
perfil, posição ou símbolo e limite de evidências. Resposta com
identidade do snapshot, status por ocorrência, coordenada e papel,
resumo de cobertura e referências curtas. Um CLI local JSON preserva
testabilidade, paginando chamadas em massa sem exportar o checkout.
LSP importa para buffers e cancelamento. MCP pode transportar as mesmas
operações quando a ergonomia justificar. O Spike 01 encontrou o
valor de Clang AST para tabelas RDD e as limitações do Serena em PRG,
macros e perfis. Os seus resultados são históricos e dispensam repetir
a integração MCP aqui.

## 20. Riscos e pontos em aberto

- A cobertura de ações pré-redução precisa de matrizes com ramos
  inativos, concatenação, stringificação, macros dinâmicas, blocos
  descartados, warnings e atualizações upstream. P1 cobre uma fronteira.
- Uma resolução final semântica nova pode afetar diagnósticos se chamar
  percursos com efeitos. A separação demonstrada em `fObserve` deve ter
  controles de não alteração do HRB e dos avisos.
- O protótipo atual de metadados aceita apenas perfis conhecidos do
  Linux/GCC. Projetos com plugins, múltiplos hbmk2, configurações
  comerciais, C inline, Windows e macOS exigem corpus adicional.
- Navegação durante edição precisa versionar buffer, perfil e
  dependências; perfis futuros e consumidores externos permanecem
  desconhecidos até haver dados explícitos.
- Precisão de despacho por alias/RDD, classes dinâmicas e macro via
  runtime depende da execução, das entradas e da seleção de área.
  Evidência de um trace serve para aquele caminho.
- `hbtest` não cobre todas as extensões, builds ou otimizações. Não foi
  executado build convencional completo com parser versionado, e sim
  observadores do parser versionado ligados ao build regenerado.
- Não houve carga concorrente real em LSP, benchmarking de uma gramática
  concorrente nem projeto comercial de grande porte.

## 21. Crítica à própria recomendação

A alternativa mais forte é A com correções locais. O índice já passa
centenas de comparações incrementais, a recusa por origem compartilhada
funciona e a seção 101 mostrou recuperação útil mantendo paridade de
execução. Para consultas e rename lexical em código salvo, padronizar
a cobertura da API e fechar poucas lacunas pode custar menos que
construir um novo contrato. Se amostras reais mostrarem que os pontos
de perda se concentram em poucos redutores e que manter patches continua
barato, essa estratégia ganha.

O contra-argumento em direção oposta é que um editor especializado deve
nascer com uma árvore física tolerante. A arquitetura E adia parte desse
investimento e pode liberar fatos semânticos cedo mas entregar contorno
inferior enquanto a edição estiver quebrada. Se uma gramática pequena
mostrar cobertura de comandos físicos e recuperação com baixo custo de
integração, a camada D deve avançar cedo. A mesma gramática não recebeu
uma prova neste spike.

Finalmente, uma ocorrência anterior ao descarte não demonstra ligação
correta ou editabilidade. A âncora pode ser sintética ou compartilhada,
e uma palavra em texto pode virar membro ou seletor em outro perfil.
E9 persiste mesmo com um grafo perfeitamente lossless. Se a solução
proposta precisar refazer a resolução Harbour em Python ou duplicar PP
para ser útil, sua premissa de manutenção econômica falha.

## 22. Custos e eficiência econômica

A rodada reusou as suítes e os casos reais do repositório, isolou os builds
A/B/C e criou um único observador alternativo para P1. O tempo de build
medido foi 20,32 s em A, 16,93 s em B e 20,58 s em C. Os processos
A/C rodaram paralelamente. A ordem e aquecimento podem influenciar.
A tabela de desempenho separa compilação do observador, primeira
análise, atualizações e consultas. Os logs dos builds e da suíte ficaram
em `/tmp`. Os artefatos compactos no Git preservam decisões, entradas
e recortes reproduzíveis.

Tempo total da sessão não aferido com relógio ponta a ponta. Houve
uma retomada solicitada, com reutilização dos três builds e dos commits
de preparação. Tokens e créditos efetivamente consumidos indisponíveis.
O volume enviado ao contexto pela interface não é observável de forma
integral. O volume do [JSON versionado](results/cases.json) é recuperável
com `wc -c`. Ferramentas utilizadas incluem Git, busca web para fontes
primárias, `rg`, Make, GCC, Bison, M4, Python, hbmk2 e GNU time.
Incertezas que justificariam análise adicional concentraram-se na união
dos dois índices, no contrato de renomeação pública e na escolha da
menor superfície de instrumentação nativa.

## 23. Recomendação para o Spike 03

Testar se uma trilha pré-redução seletiva fecha a divergência entre a
sessão e o SQLite sem introduzir uma segunda semântica. Usar o mesmo
corpus para A, um protótipo B/E e o controle convencional. Começar por
IIF e array, rotinas públicas/estáticas em dois módulos, blocos
descartados, concatenação de PP e nomes observáveis em runtime. Definir
aceitação em termos de precisão de vínculo provado, relatório explícito
de lacunas, paridade de HRB/avisos e custo incremental medido. Para a
experiência editorial, comparar contorno físico mínimo com recuperação
Bison em uma sequência real de edições, antes de escolher uma gramática
nova. Esta seção delimita uma hipótese para futuro trabalho.

## 24. Handoff para revisão independente pelo GPT-6.3 Astra

1. Começar por `reproduce.sh`, fixando A/B/C. Conferir E1/E9/E11 antes
   de ler as recomendações. Esses casos podem refutar premissas sobre
   cobertura, normalização de HRB e independência de perfil.
2. Auditar se o núcleo de `project_symbols.py` que encontra a referência
   escrita em E1 pode ser aproveitado com marcação correta de certeza,
   reduzindo o patch nativo. Verificar o que o `incomplete` protege.
3. Repetir a prévia E9 com uma fronteira fechada de consumidores
   declarados e com um nome exportado a configuração externa. Julgar a
   responsabilidade da API ao reportar as duas situações.
4. Confirmar se a interface proposta precisa de árvore pré-redução
   ou se bastam eventos de ocorrência e escopo. Procurar o menor
   contraexemplo de PP em que o grafo seletivo perde um contribuinte.
5. Contestar custo e necessidade da camada editorial com um traço de
   edição multiunidade e os critérios da seção 15. Nenhum resultado hoje
   mede um parser independente para Harbour.

Entrada [SPEC.md](SPEC.md), hipóteses e critérios [EXPERIMENTS.md](EXPERIMENTS.md),
reprodução [README.md](README.md), casos [cases/](cases/), resultados
[cases.json](results/cases.json) e [controls.txt](results/controls.txt).
