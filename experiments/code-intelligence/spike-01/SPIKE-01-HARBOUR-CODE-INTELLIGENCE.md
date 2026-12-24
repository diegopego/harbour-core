# SPIKE 01 — Harbour Core Code Intelligence

## 1. Resumo executivo

O clangd melhorou a navegação no C ativo do Harbour. Uma consulta a `hb_itemCopy` devolveu 143 locais em 20 arquivos e agrupou chamadas de entrada em 98 chamadores. A definição do símbolo gerado pelo Bison também pôde ser seguida até o código C comum. A configuração recompilada em Linux/GCC passou nas 5.033 verificações do `hbtest`, e todas as 792 entradas capturadas da compilação foram conferidas contra as receitas executadas.

A vantagem termina onde a relação depende do pré-processador Harbour, da seleção de perfil ou de despacho por tabela. No caso de SEEK, o LSP encontra a macro, o campo e o inicializador quando consultados separadamente. A AST tipada do Clang recuperou diretamente o vínculo do campo `seek` com quatro entradas de drivers. O PPO, o PPT e um executável Harbour fecharam o caminho até a regra original. O nome `hb_dbfSeek` que aparece na tabela DBF expande para NULL.

O Serena 2.1.0 funcionou pelo MCP sobre stdio em um processo isolado autorizado fora da sandbox. Encontrou as mesmas 143 referências de `hb_itemCopy`. Em contrapartida, uma consulta ao nome gerado `HB_FUN_DBSEEK` devolveu usos da macro `HB_FUNC` referentes a outras funções. Para a consulta equivalente de `hb_itemCopy`, a resposta MCP foi 4,1 vezes maior que o JSON-RPC do clangd e demorou 1,58 s contra 2,61 ms na rodada observada. As condições dos processos diferem e esses números servem para dimensionar o custo, sem estimar um multiplicador universal.

A recomendação é começar com `rg`, consultas pequenas ao clangd local e provas nativas do Harbour. O próximo experimento deve testar um adaptador de consulta de leitura com resultados compactos e perfil explícito, comparando-o com o fluxo manual em perguntas inéditas. Vale incluir a extração de tabelas de RDD pela AST como operação especializada. O custo e os erros observados no Serena tornam prematura sua ativação automática.

## 2. Ambiente experimental

| Item | Observação |
|---|---|
| Host | Ubuntu 24.04.5 LTS, x86_64, kernel Linux 7.0.0-44-generic, shell Bash. Intel i7-12700K, 16 CPUs lógicas, 31 GiB de RAM, cerca de 29 GiB livres no volume de `/tmp` no início. |
| Sessão | Codex com contexto de IDE e ferramentas de shell em sandbox gerenciada. O binário CLI encontrado no PATH respondeu `codex-cli 0.180.0`. Isso identifica o binário consultado. A versão exata do executor da sessão ficou indisponível. |
| Permissões | Leitura local, escrita no workspace e em /tmp, com metadados e diretórios reservados protegidos. Downloads públicos específicos foram aprovados pelo revisor automático. DNS falhou no shell padrão. A abertura de socket IPv4 e o ptrace via strace retornaram EPERM. O cliente web da sessão serviu para consulta pública de documentação, com termos genéricos. |
| Processos | `exec` sustentou build e servidores locais em subprocessos com pipes. O comportamento de MCP stdio variou com a sandbox, conforme a seção 8. |
| Ferramentas originais | Git 2.43.0, ripgrep 14.1.0, GNU Make 4.3, GCC/G++ 13.3.0, Clang 18.1.3, Python 3.12.3 como `python3`, uv/uvx 0.12.9, Node v24.18.0, npm 11.16.0, Bison 3.8.2, M4 1.4.19. |
| Ausentes do PATH inicial | clangd, llvm-config, llvm-ar, Bear, compiledb, intercept-build, ctags, cscope, cppcheck, Serena, harbour, hbmk2 e hbpp. Havia Clang e bibliotecas LLVM 18 do sistema, além de executáveis Harbour em `bin/linux/gcc` do checkout. |
| Ferramentas da prova | clangd 18.1.3 Ubuntu 1ubuntu1 e clang-tools-18 extraídos de pacotes Ubuntu. Serena 2.1.0 em ambiente uv privado no commit `5e4f5cd173c7ff3eed37ee3f1de6c266b937c5dc`, SDK MCP 2.2.0. Harbour e hbmk2 3.2.1dev `r2612110204` recompilados. hbpp do mesmo build. Seu help expõe a interface e a proveniência é a revisão do build. |

O padrão de alocação de recursos do host e o cache de páginas do SO ficaram fora do controle. Os testes de cache frio e aquecido do clangd se referem ao cache persistente do clangd.

## 3. Caracterização do repositório

Fork `diegopego/harbour-core`, branch `experiment/code-intelligence-spikes`, revisão `7443380869dc1ca8ea62b8a075f9dd0030e5ec11`. Árvore Git limpa antes e após o teste. O build usou `git archive` dessa revisão, excluindo produtos locais, histórico do editor e metadados Git. `doc/ast/STATUS.md` era a trilha de outro trabalho, no branch `experiment/consolidate`. As medições deste relatório são da revisão do spike.

O Git lista 4.187 arquivos e 68.493.937 bytes. O agrupamento de extensões C, Harbour, headers, arquivos de projeto e gramáticas usado no inventário ocupa 48.734.269 bytes e 1.468.457 linhas físicas, contando comentários e gerados versionados. A extensão serve como classificação aproximada de linguagem. Alguns arquivos `.c` são fragmentos incluídos por outros arquivos.

| Extensão | Arquivos | Linhas físicas |
|---|---:|---:|
| C `.c` | 1.236 | 1.085.984 |
| C `.h` | 267 | 91.283 |
| Harbour `.prg` | 1.183 | 234.408 |
| Harbour `.ch` | 196 | 24.542 |
| Catálogos `.hbx` | 77 | 8.582 |
| Projetos `.hbp` | 122 | 3.057 |
| Configuração `.hbc` | 88 | 670 |
| Bison `.y` | 2 | 4.085 |
| Bison `.yyc` e `.yyh` | 4 | 11.748 |
| C++ `.cpp` | 1 | 4.098 |
| Outros de interesse | 120 `.mk`, 95 `.py`, 69 `.hbm`, 19 `.hb` | Inventário completo em `results/inventory.json` |

| Diretório | Total | .c | .prg | Papel |
|---|---:|---:|---:|---|
| src/vm | 54 | 47 | 1 | Interpretação de p-code, itens, memória, GC, pilhas e threads |
| src/compiler | 30 | 26 | 0 | Gramática, análise, tipos, símbolos, geração C/HRB e hooks experimentais |
| src/macro | 7 | 3 | 0 | Lexer, gramática e instanciação do otimizador para macros em runtime |
| src/pp | 6 | 4 | 0 | Regras, tokens, expansão e geração da tabela de comandos padrão |
| src/rdd | 71 | 38 | 23 | Áreas de trabalho, registro de drivers, DBF e índices, USRRDD |
| src/rtl | 321 | 223 | 74 | API e biblioteca de runtime, terminais, arquivos, rede e datas |
| src/common | 21 | 20 | 0 | Helpers e otimizações compartilhadas |
| include | 149 | 3 | 0 | 72 headers C, 59 headers Harbour e fragmentos reutilizados |
| contrib | 1.978 | 506 | 619 | Bibliotecas, conectores e integrações opcionais |
| tests | 610 | 10 | 408 | Programas de teste e ferramentas experimentais AST |
| utils | 55 | 1 | 15 | `hbmk2`, `hbtest`, `hbi18n` |
| config | 131 | 0 | 0 | GNU Make recursivo, perfis, SO e toolchains |

Há cópias vendorizadas de PCRE, zlib, IJG JPEG, libpng e componentes auxiliares em `src/3rd`. Esta configuração empregou as cópias locais de PCRE e zlib. X11, curses, slang e gpm ficaram indisponíveis no perfil selecionado. Integrações opcionais como curl, OpenSSL e bancos de dados dependem do ambiente e dos projetos contrib. Veja `README.md:152`, `:394`, `:474`, `:657` e `:1552`.

## 4. Capacidades originais do Codex

O agente teve shell, Git, `rg`, leitura pontual, scripts, execução de compiladores e ferramentas MCP do host para serviços conectados. O comando `codex mcp list` no CLI local informou lista vazia de servidores externos configurados ali. Skills locais estavam disponíveis nesta sessão por catálogo. `codex features list` reportou `hooks` estável e ativo no CLI, `external_agent_memory_import` ativo e `memories` estável e desativado. Flags do CLI e conectores da sessão são observações em superfícies diferentes. A documentação pública descreve MCP, skills, AGENTS.md, hooks e memórias. [Documentação de personalização](https://learn.chatgpt.com/docs/customization/overview) · [Arquitetura de plugins](https://developers.openai.com/plugins/concepts/plugins)

O catálogo desta sessão ofereceu busca textual via shell. Nenhuma ferramenta nativa para definition, references, call hierarchy, índice semântico do checkout ou conexão LSP direta foi identificada. O contexto da IDE forneceu os arquivos abertos, sem uma operação invocável de navegação de símbolos. A documentação sobre integrações externas com IDE serve como indício de uma opção futura de integração. [Exemplo de integração JetBrains MCP](https://developers.openai.com/blog/skyscanner-codex-jetbrains-mcp)

## 5. Linha de base e investigações originais

A bateria textual foi executada na cópia antes da configuração da inteligência estrutural. `baseline.py` registra cada comando `rg`, duração do subprocesso, quantidade de linhas, bytes brutos e arquivos distintos com ocorrências. Os totais abaixo cobrem buscas instrumentadas. Houve leituras isoladas adicionais para validar relações, cujo volume e tempo total por caso ficaram indisponíveis. A unidade de tempo da tabela é milissegundo, arredondada.

| Caso | Buscas | Arquivos com acertos | Linhas brutas | Bytes | Soma dos subprocessos | Confiança |
|---|---:|---:|---:|---:|---:|---|
| C1 SEEK | 3 | 20 | 83 | 6.459 | 18 | Alta no fluxo testado DBFCDX |
| C2 HB_ITEM | 2 | 70 | 465 | 32.299 | 16 | Alta nos casos exercitados e semântica lida |
| C3 adição | 1 | 20 | 50 | 4.856 | 6 | Alta para a reprodução e rotas identificadas |
| C4 GC | 2 | 12 | 74 | 4.935 | 12 | Alta para o ciclo testado |
| C5 RDDFUNCS | 2 | 17 | 200 | 18.005 | 16 | Alta para o layout local e o caminho de herança |

### C1 — SEEK até DBFCDX

1. `include/std.ch:346–352` embute a condição `HB_COMPAT_C53`. A regra com C53 aceita `SOFTSEEK` e `LAST`. Emite `dbSeek(exp, segundo, terceiro)`, usando NIL quando a posição opcional está ausente. A regra comum aceita `SOFTSEEK` e emite dois argumentos. O build exercitado usa regras embutidas com C53, como mostram `include/hbsetup.ch:57` e o PPO de `seek.prg`.
2. A ordem do carregamento importa. `src/compiler/ppcomp.c:446–466` carrega `-u<arquivo>` antes de incorporar as definições de CLI, e carrega `-u+<arquivo>` depois. Por isso a primeira prova falhou nos dois perfis com `-u std.ch` mesmo usando `-d`. O experimento discriminante usou `-u -u+<std.ch>`. Obteve E0030 e SEEK físico no PPO sem C53, e `dbSeek("AAA", …, …)` no PPO com C53.
3. `src/rdd/dbcmd.c:708` define `HB_FUNC(DBSEEK)`, expandida para `HB_FUN_DBSEEK` conforme `include/hbdefs.h:1658–1679`. O C emitido a partir da sonda contém `HB_FUNC_EXTERN(DBSEEK)`. A função pega a área atual, avalia valor e flags, chama `SELF_SEEK`, consulta `SELF_FOUND` e devolve o indicador. A flag de soft seek usa o SET da sessão quando o segundo argumento não é lógico. Área inexistente e chave NIL têm caminhos de erro distintos.
4. `include/hbapirdd.h:550`, `:627`, `:651` e `:826` descrevem a área e o ponteiro `lprfsHost->seek`. `src/rdd/wacore.c:476` fornece a área ativa. `src/rdd/wafunc.c:111–131` associa `lprfsHost` à tabela no nó do RDD.
5. `src/rdd/workarea.c:2411–2446` monta o nome `<driver>_GETFUNCTABLE` e localiza o símbolo dinamicamente. `src/rdd/dbfcdx/dbfcdx1.c:9998–10077` registra o nome Harbour `DBFCDX_GETFUNCTABLE` e preenche a tabela via `hb_rddInheritEx`, com tentativas DBFFPT, DBFDBT e DBF. A função de herança copia a tabela pai e substitui slots presentes. Na tabela CDX o slot aponta para `hb_cdxSeek` em `:6637`, inicializado em `:9852`. `hb_cdxSeek` trabalha com chave, ordem, posicionamento e estado found. Consultar `SUPER_SEEK` permite ver o caminho pelo pai, quando usado.
6. O programa com `REQUEST DBFCDX`, duas chaves e índice produziu `SOFT .F. CCC` para a chave inexistente BBB e `EXACT .T. AAA` para AAA. `nm` confirmou `HB_FUN_DBSEEK` e `hb_cdxSeek` no binário. Testes relacionados incluem `tests/largefil.prg:32` e a sonda nova. NTX, NSX e SIXCDX oferecem implementações próprias ou compiladas a partir do fonte CDX. USRRDD também medeia o slot. A AST mostrou uma tabela DBF com slot nulo e o fluxo de herança determina o comportamento final.

### C2 — HB_ITEM e `hb_itemCopy`

Declaração pública em `include/hbapiitm.h:161`, definição em `src/vm/itemapi.c:1663`, estrutura discriminada em `include/hbapi.h:393`. O trabalho textual começou pelas referências e precisou distinguir chamadas, declaração, nome exportado e strings de trace. Consumidores incluem a VM, pilha, arrays, hashes, variáveis dinâmicas, APIs da RTL e contrib como XHB. Três exemplos verificáveis são `src/vm/arrays.c:433`, `src/vm/hashes.c:1129` e `src/vm/memvars.c:274`.

A rotina sinaliza erro interno para destino idêntico à origem, limpa o destino complexo, copia os campos e remove `HB_IT_DEFAULT`. Strings alocadas usam `hb_xRefInc` em `src/vm/fm.c:994`. Arrays, hashes e blocos mantêm o objeto compartilhado via `hb_gcRefInc`. Referências BYREF podem incrementar uma memvar ou base array, executar callback EXTREF, ou virar NIL no caso de enumeradores. Ponteiros coletados do tipo single perdem o direito de coleta na cópia. `hb_itemClear` executa o caminho inverso conforme os tipos. `hb_itemCopyToRef` e `hb_itemCopyFromRef` aplicam regras adicionais de resolução de referência.

A sonda C chamada a partir de Harbour liberou a origem da string depois de copiar e confirmou que a cópia continuava legível. Alterar um array pela origem afetou a cópia e seu conteúdo permaneceu após a liberação do item original. Uma mudança na função teria efeito potencial em retenção, liberação prematura, destrutores e semântica de compartilhamento. A prova não executou enumeração, EXTREF, self-copy ou todos os casos de refcount.

### C3 — Adição da expressão à VM

`src/compiler/harbour.y:967` reconhece `Expression '+' Expression` e chama `hb_compExprNewPlus`, que cria `HB_EO_PLUS` em `src/common/expropt1.c:888`. `include/hbexprb.c:3977–4045` reduz operandos e emite código. `src/common/expropt2.c:753` contém dobramento e tratamento de casos constantes. O caminho geral emite `HB_P_PLUS`, valor 72 em `include/hbpcode.h:139`. O dispatch em `src/vm/hvm.c:1401` passa operandos de pilha a `hb_vmPlus` e retira o segundo item. `hb_vmPlus` em `:3285` tem caminhos para inteiros e promoção em overflow, outros numéricos, concatenação, datas e timestamps, sobrecarga de operador e substituição por erro. A geração de C real via `src/compiler/gencc.c:933` usa `hb_xvmPlus`, que chama a mesma operação de VM. Há atalhos no emitente para operandos constantes e operações compostas.

A gramática de macros em `src/macro/macro.y:642` constrói a mesma classe de expressão com contexto próprio. `src/macro/macroa.c` e `macrob.c` instanciam o código compartilhado com `HB_MACRO_SUPPORT`. Em execução, `src/vm/macro.c:200` executa o p-code compilado. No programa mínimo, `-gc2` mostrou `HB_P_PUSHBYTE, 42` para a soma literal e `HB_P_PLUS` para a função com parâmetros. `-gc3` mostrou `hb_xvmPlus()` e operações macro. A execução devolveu `ADD 42 42 42`, incluindo a expressão de macro avaliada sobre duas PRIVATE.

### C4 — Coleta de referências circulares

`src/vm/garbage.c:95–153` define cabeçalho, flag de uso e listas circularmente ligadas de blocos correntes, travados e pendentes de liberação. O tipo registra callbacks de marcação e limpeza. A contagem de referências libera valores em caminhos diretos, enquanto o coletor identifica blocos inacessíveis que continuam com referências entre si.

`hb_gcItemRef` em `:479` segue referências, arrays, hashes, blocos e ponteiros coletados. Callbacks em `src/vm/arrays.c:123`, `src/vm/hashes.c:138` e `src/vm/codebloc.c:89` seguem elementos, chaves e capturas. `hb_gcCollectAll` em `:574` suspende as threads quando necessário, usa a flag alternada como marca inicial e percorre raízes de pilha, estáticos, classes e blocos travados. Move os inacessíveis para lista separada com flag de remoção, alterna a flag para a próxima coleta, retoma as threads e chama os callbacks de limpeza antes da liberação. Isso reduz interferência de callbacks que soltam outros blocos durante a passagem. Entradas incluem `HB_GCALL`, coleta automática sob condições em `garbage.c:223` e encerramento da VM.

`tests/destruct.prg:56–75` já constrói um array autorreferente. A sonda nova conservou um ciclo com objeto enquanto o array era raiz e viu o destrutor somente após retirar a raiz e forçar nova coleta. Saída `ROOTED 0` e `UNREACHABLE 1`. O alcance é um caso single-thread executado, sem prova geral sobre sincronização, reentrada ou ressurreição.

### C5 — Impacto hipotético sobre RDDFUNCS

`include/hbapirdd.h:640–793` define o conjunto posicional de ponteiros de função. `RDDNODE` guarda duas tabelas por valor em `:795–806`. O host da área aponta para uma delas. `src/rdd/workarea.c:2487–2538` copia tabelas com `sizeof(RDDFUNCS)` e percorre seus membros como slots do tipo genérico `DBENTRYP_V`. O nó é alocado durante o registro na mesma unidade. `src/rdd/usrrdd/usrrdd.c:2872–2915` projeta a tabela para o RDD definido em Harbour e itera com `RDDFUNCSCOUNT`. A API de registro expõe a tabela, ponteiros e tamanho contratado.

A sonda C mediu RDDFUNCS de 800 bytes, 100 ponteiros de 8 bytes, `seek` no offset 56 e último slot no offset 792. RDDNODE tem 1.648 bytes, com tabelas nos offsets 40 e 840. Em consequência, um campo no meio deslocaria inicializadores posicionais e os offsets posteriores. Um ponteiro acrescentado ao final também mudaria o tamanho das tabelas e os offsets dos membros seguintes de RDDNODE, com risco para objetos e plugins compilados antes. Um campo de dados quebraria a premissa do loop sobre ponteiros de função no perfil observado. O código de emulação para USRRDD, os índices do protocolo, os tipos de casts, as versões dos objetos e as tabelas de drivers precisam ser auditados em conjunto. A sonda mediu o layout existente em x86_64 sem editar a estrutura.

## 6. Sistema de compilação e Compilation Database

A raiz e os Makefiles subordinados usam as regras em `config/rules.mk:1–44` e `config/linux/gcc.mk:15–19`. O build começa pelas ferramentas necessárias e depois compila cada subsistema sob seu diretório `obj/linux/gcc`. O compilador Harbour converte PRG em C. Bison gera os parsers de compilação e de macro. `hbpp` gera `pptable.c` a partir de `include/hbstdgen.ch` e participa da geração de `include/hbverbld.h`. O build convencional usa o parser gerado por Bison 3.8.2 neste perfil. O snapshot inclui alternativas versionadas em `.yyc/.yyh`.

O perfil foi `HB_PLATFORM=linux HB_COMPILER=gcc HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no HB_BUILD_3RDEXT=no HB_REBUILD_PARSER=yes make -j8`. O log atestou Linux/x86_64, GCC, uso de bibliotecas estáticas e dependências vendorizadas. As receitas de C incluíram `-I.`, `-I../../…/include`, `-W -Wall -O3` e parâmetros locais conforme a unidade. O registro encontrou 280 entradas com `HB_HAS_PCRE` e `HB_HAS_ZLIB`, 300 com `PCRE_STATIC` e 24 com `HB_MT_VM`. Curvas de dependência foram observadas em Make e na sonda `harbour -gd`, cuja saída `.d` ligou o programa a `hbclass.ch` e ao include transitivo `hboo.ch`. `hbmk2 --hbinfo` produziu JSON de plataforma, compilador, CPU, caminhos de include, nome e tipo do target e árvore HBC. Isso complementa a CDB para projetos Harbour.

Não havia CDB utilizável no checkout inicial. Bear e compiledb estavam ausentes. Consideramos Bear e o intercept-build com captura de execuções, compiledb/comandos de `make -n` e coleta dos comandos do Make como controle. Receitas em modo seco podem dar a forma do comando, mas arquivos gerados e diretórios precisam existir e há invocações de `hbmk2` no build. O intercept-build 18 capturou o build real. O Make explicitava GCC enquanto o interpositor serializou `cc`. `cdb.py` validou todos os argumentos contra as receitas GCC, preservando a ordem dos demais argumentos e tolerando o reposicionamento de `-c`. A CDB validada usa `/usr/bin/gcc` em `arguments[0]`. O build e a captura juntos duraram **19,53 s**. Não foi estimado o custo marginal do interpositor.

| Subsistema | C rastreados | C rastreados com TU própria | TUs distintas incluindo gerados |
|---|---:|---:|---:|
| compiler | 26 | 23 | 24 |
| macro | 3 | 3 | 4 |
| pp | 4 | 4 | 5 |
| vm, incluindo vmmt | 47 | 24 | 26 |
| rdd | 38 | 38 | 61 |
| rtl | 223 | 210 | 284 |
| common | 20 | 20 | 20 |
| contrib | 506 | 0 | 0 |
| Repositório | 1.236 | 638 | 769 |

Há **792 receitas elegíveis de compilação C** efetivamente executadas e registradas, **769 caminhos C distintos**, dos quais **131 gerados**. São 23 caminhos repetidos por variantes, concentrados na VM. Todos os arquivos, diretórios de trabalho e includes explícitos existem. A lista de símbolos dos parsers gerados e as consultas sobre `dbcmd.c`, `dbfcdx1.c`, `itemapi.c`, `garbage.c` e `workarea.c` confirmaram análise dos componentes críticos. Algumas fontes importantes entram por inclusão. `hvm.c` integra a TU `hvmall.c`, e `dbfcdx1.c` é também incluído em `sixcdx1.c`. As contagens de TUs próprias não medem cobertura semântica de cada arquivo, e a configuração Linux exclui contrib, drivers/recursos de outros perfis e ramos inativos. A prévia de CDB do clangd enfileirou 769 comandos. O teste de pré-processamento GCC em duas receitas `hvmall.c` comprovou que `hvm.c:955` aparece somente na variante MT. Essa chamada ficou fora das referências do clangd no ensaio. Consulte `results/vm-profile.json`.

## 7. clangd pelo cliente LSP

`lsp.py` inicia o servidor com background index e quatro workers, negocia UTF-16, abre arquivos, atende pedidos de progresso, aguarda `backgroundIndexProgress/end`, executa o corpus e finaliza com shutdown/exit. Consultas ficam ancoradas por trecho de fonte em `cases.json`. Ambos os processos cumpriram o sinal de fim e usaram os mesmos comandos. A inicialização capturou as capacidades anunciadas. [Instalação e CDB](https://clangd.llvm.org/installation) · [Modelo de indexação](https://clangd.llvm.org/design/indexing) · [Extensões de protocolo](https://clangd.llvm.org/extensions)

| Rodada | Até fim do índice | Processo completo | CPU usuário + sistema | RSS máx. |
|---|---:|---:|---:|---:|
| Fria | 3,965 s | 5,21 s | 16,92 s | 598.268 KiB |
| Aquecida | 0,239 s | 1,50 s | 2,01 s | 463.628 KiB |

Uma amostra por condição. O índice de projeto ficou com cerca de 9,59 MB de conteúdo em 1.196 arquivos, incluindo shards de headers, e aproximadamente 13 MiB alocados em disco. A CPU agregada na rodada fria foi cerca de 3,25 CPUs em média. A leitura de RSS usa GNU time, sem medir o pico agregado simultâneo de uma árvore de processos.

A bateria obteve resultados em 14 de 21 âncoras para definition, declaration, references e hover. TypeDefinition encontrou oito casos, incluindo `seek` → tipo do ponteiro em `include/hbapirdd.h:627`. DocumentSymbol devolveu resultados em quatro arquivos, inclusive para `std.ch` tratado como fonte C, com símbolos espúrios e 20 diagnósticos de erro. Sete chamadas prepararam hierarquia e produziram incomingCalls. As sete consultas outgoingCalls devolveram JSON-RPC `-32601`, apesar de `callHierarchyProvider` anunciado. Implementation foi aceito e devolveu vazio nos 21 casos. WorkspaceSymbol devolveu resultados nas oito buscas, com candidatos aproximados que exigem confirmação pelo nome e local.

Nos arquivos C/H abertos houve nove avisos, sem erro de severidade 1. Os avisos incluem headers considerados não usados e o contador do parser Bison. O log confirma CDB direta para o parser gerado e comando inferido de `hvmall.c` para `hvm.c` quando aberto. Um clique em `hb_itemCopy` na própria definição leva à declaração em `include/hbapiitm.h:161`. Esse é um efeito observado da posição consultada. O resultado de definition varia com a posição e por isso a interface deve expor o local de origem e o método usado.

## 8. Serena MCP

O tag testado foi `v2.1.0`, o maior tag encontrado na consulta pública durante o spike. A instalação em diretório uv privado usou o código do tag, com dependências resolvidas e inventariadas em `serena-requirements.txt`. A documentação prevê configuração no cliente Codex ou no projeto, contexto `codex`, backend LSP e chave de linguagem `cpp`. Serena seleciona o primeiro servidor configurado que suporta um arquivo. A prova fixou `ls_path` no mesmo clangd 18.1.3 do LSP direto e usou o `compile_commands.json` absoluto na raiz explícita. A documentação informa clangd 19.1.2 como padrão para download gerenciado nessa versão. O maior grau de comparabilidade veio de fixar o binário em comum. [Configuração Serena no tag](https://github.com/oraios/serena/blob/v2.1.0/docs/02-usage/050_configuration.md) · [Configuração de clientes](https://github.com/oraios/serena/blob/v2.1.0/docs/02-usage/030_clients.md)

| Etapa | Evidência |
|---|---|
| Instalado | Serena 2.1.0 em uv e dependências privadas. Nenhuma alteração na instalação global. |
| Inicializado | Projeto explícito `harbour-spike01`, configuração `.serena/project.yml`, modo `interactive`, contexto `codex`, dashboard e GUI desligadas. |
| Conectado ao clangd | Log mostra argv do clangd fixado, handshake LSP e CDB na raiz experimental. |
| MCP completo | Em subprocesso autorizado fora da sandbox, negociação MCP `2025-06-18`, `tools/list` e 40 `tools/call` com respostas. `initialize` levou 739 ms, lista de 23 ferramentas 2,8 ms e 29.947 bytes. Fechamento por EOF e clangd terminou com código 0. |
| Respostas corretas | Sim para exemplos C convencionais, visão dos símbolos e busca textual na regra SEEK. Houve resultados estruturalmente errados em macros, além de vazios e erros de escopo. |
| Invocação direta desta sessão | O Serena foi acionado pelo cliente experimental. As ferramentas da sessão Codex ficaram com o catálogo original. |
| Sessões futuras | A integração stdio é documentada no CLI/app. A ativação automática e a necessidade de reinicialização da sessão nesta instalação ficaram sem teste. O fluxo de CLI/IDE pode ter raiz diferente do projeto, por isso convém passar explicitamente `--project`. |

A primeira configuração mínima sem `projects: []` falhou na leitura do YAML global. Sem `SERENA_HOME`, até o help tentou criar diretório global e recebeu EROFS. Com a configuração corrigida, tanto o SDK MCP quanto o cliente por JSON-RPC de linhas passaram pelo start do processo e ficaram sem resposta a initialize dentro da sandbox. O resultado se repetiu com servidor mínimo MCP, dois modos de stdio, versões de protocolo alternativas e AnyIO 4.13.0 do lockfile. O servidor mínimo respondeu fora da sandbox e a rodada Serena também. Isso localiza a diferença no ambiente de execução sob sandbox. O mecanismo de bloqueio no transporte ficou indeterminado, e `ptrace` estava vedado.

O Serena tentou, na primeira inicialização, um envio de informação de uso bloqueado pelo DNS. O código de `src/serena/agent.py:751–770` no tag mostra apenas SO, contexto, backend, interface, versão e dashboard nesse tráfego. A partir dali usamos `SERENA_USAGE_REPORTING=false`, inclusive no ensaio autorizado. A execução usou ferramentas de leitura local e não enviou fonte ou índice para processamento externo.

A rota nativa `apply_ex` funcionou dentro da sandbox e serviu para repetir consultas dirigidas, sem travessia pelo transporte MCP. Tanto a rota nativa quanto o MCP expuseram `find_symbol`, `find_referencing_symbols`, `get_symbols_overview`, `find_declaration`, `find_implementations`, `search_for_pattern` e memória. `find_file` e call hierarchy não estavam expostos nesse contexto C. Uma memória sintética já gravada foi listada e lida em processos separados. A tentativa de escrita foi rejeitada em `read_only: true`. Alguns comandos de edição ainda constavam em `tools/list`, embora fora do conjunto ativo. A superfície de leitura deve ser validada também por chamadas reais. `cpp` recusou o PRG de `hbtest`, enquanto a busca por padrão encontrou as duas regras no CH. Sem autorização adicional para backends, o suporte multilíngue observado ficou restrito a esse comportamento.

A exclusão de `obj/` afetou a camada Serena e escondeu o parser gerado mesmo quando o clangd o indexou pela CDB. Uma segunda rodada removeu essa exclusão e a filtragem por gitignore, reaproveitou o índice e recuperou o resumo de símbolos do parser. No projeto, o cache adicional chegou a cerca de 8,6 MB após as rodadas, além do cache clangd. A rodada MCP durou **14,39 s**, com 67,70 s de CPU somada e 724.244 KiB de RSS máximo. A rota nativa inicial durou 18,34 s, com a rodada ajustada em 4 s. Serena usou o paralelismo padrão do clangd nas suas rodadas. Esses valores incluem o servidor e o trabalho de carregamento e resolução associado ao corpus.

## 9. Benchmark comparativo

Cada célula mostra número de operações, bytes brutos e soma de latências em ms. A coluna LSP é a rodada aquecida, após o progresso terminar. As operações do MCP excluem handshake e ferramentas indisponíveis, mas incluem respostas de erro. A rotina híbrida projeta evidências já obtidas, portanto a latência dela é o custo de agregação, sem incluir aquisição. Para reproduzir, use os traços completos e os scripts. As baterias de capacidades têm granularidades diferentes e as latências acumuladas não são tempos de uma tarefa humana equivalente.

| Caso | rg | LSP direto | Serena MCP | Evidência produzida no fluxo híbrido |
|---|---:|---:|---:|---|
| C1 SEEK | 3 / 6.459 / 18 | 39 / 62.693 / 275 | 9 / 240.908 / 5.450 | PPO, definição da macro, associação tipada do slot e execução DBFCDX |
| C2 HB_ITEM | 2 / 32.299 / 16 | 17 / 209.504 / 47 | 2 / 85.558 / 1.688 | API e 143 locais filtrados, com sonda de compartilhamento |
| C3 Adição | 1 / 4.856 / 6 | 16 / 8.387 / 181 | 4 / 9.734 / 657 | Opcode, chamada no C real e resultado nos três caminhos |
| C4 GC | 2 / 4.935 / 12 | 18 / 12.328 / 45 | 2 / 3.638 / 318 | Referências à coleta mais o testemunho do destrutor |
| C5 RDDFUNCS | 2 / 18.005 / 16 | 16 / 18.144 / 78 | 4 / 49.764 / 1.216 | Declaração, usos, slots da AST e layout medido |

Em 173 consultas da bateria LSP, as respostas somaram 444.587 bytes e a mediana de latência por operação foi 0,266 ms com cache aquecido e 0,246 ms na rodada fria após indexação. Entre as 40 chamadas MCP, foram 534.047 bytes e mediana de 115 ms, com dez respostas sinalizando erro. O fluxo híbrido `hybrid.py` montou cinco respostas em **4.896 bytes** e 0,02 s de processo. São resultados compactados selecionados com conhecimento adquirido, sem um ensaio cego de produtividade.

### Casos adicionais e controles verificados

| Caso | Relação verificada no fonte ou compilador | Resultado observado |
|---|---|---|
| A1 alias GETE | `src/rtl/gete.c:58,90` e `include/hbdefs.h:1679` ligam GETE a GETENV | LSP achou os nomes gerados via workspace/symbol, porém a seleção em argumentos de macro teve definition vazia. Serena achou o símbolo e referências contaminadas por outros usos de HB_FUNC_TRANSLATE. |
| A2 funções static | CDX e SIXCDX compilam o mesmo fonte via inclusão. `nm` mostra em cada objeto `t HB_FUN__GETFUNCTABLE` e `t hb_cdxSeek`. NTX tem nome distinto. | O índice pode colapsar localizações físicas das variantes. A busca de workspace trouxe NTX como correspondência aproximada. Serena incluiu `src/rdd/dbf1.c:6964` ao pedir referências da função de CDX. |
| A3 macro aninhada | `HB_ISNIL(1)` em dbcmd.c → `include/hbapi.h:225` → `src/vm/extend.c:142` | LSP navegou para a definição da macro e achou 41 usos indexados. Serena por nome de símbolo devolveu vazio para a macro. A relação completa pode ser derivada do corpo e conferida no código. |
| A4 despacho SUPER | `include/hbapirdd.h:997` resolve via `_SUPERTABLE` | LSP achou a macro e dois pontos, mas implementation vazio. Serena não ofereceu a entidade por nome. A resolução dinâmica depende do registro e da supertabela. |
| A5 parser gerado | Ação da gramática no `harboury.c` gerado em linha 5232 chama `hb_compExprNewPlus` | LSP chegou ao C comum e ao header de declaração. Serena ignorou o arquivo na configuração inicial. Permitir o diretório recuperou visão de símbolos. |
| A6 ramo inativo | `src/rtl/filesys.c:1323–1326` contém `GetLastError()` no ramo Windows | rg encontra a posição física. O LSP retorna vazio naquele ramo no perfil Linux, assim como Serena. O comportamento respeita o perfil e deixa uma lacuna para buscas multiplataforma. |

A validação cruzada de C2 identificou 168 linhas com o token em `rg` e 143 posições idênticas no LSP e no Serena, todas presentes em `rg`. O conjunto de 25 linhas adicionais inclui a definição de `hb_itemCopy`, strings de trace, exportação, chamadas em contrib e a chamada MT demonstrada por pré-processamento GCC. Essas classes têm semânticas distintas. As 143 posições representam a resposta observada, com três pontos auditados no fonte, e a contagem não mede recall total do projeto. Na requisição isolada de referências, clangd enviou 20.562 bytes em 2,61 ms. Serena MCP enviou 85.109 bytes em 1.582 ms e agrupou os mesmos locais por escopo. A resposta nativa do Serena ocupou 42.505 bytes. O retorno MCP inclui apresentações redundantes nos campos `content` e `structuredContent`, além dos snippets. Para apresentação a um agente, a seleção por quantidade de locais e o descarte de campos duplicados têm valor medido em bytes.

## 10. Casos de sucesso

- `hb_itemCopy`, `hb_gcCollectAll` e `hb_rddInheritEx` têm referências e contexto de chamadas recuperáveis, com menos trabalho manual de separar a identidade do símbolo em cada linha.
- O LSP oferece uma ponte concreta do parser Bison gerado para `src/common/expropt1.c:888`, sem busca pelo nome original da regra.
- A análise das tabelas de RDD por AST, demonstrada em `rdd_ast.py`, resolve a associação de slot e inicializador usando os tipos e a ordem do `InitListExpr`. A extração devolveu `hb_cdxSeek` em CDX e SIXCDX, `hb_ntxSeek`, `hb_nsxSeek` e nenhum destino no slot nulo de DBF. A prova usou cinco TUs Clang em 0,46 s. Herança, substituição posterior e seleção da área continuam sendo relações separadas verificadas no código/runtime.
- O Serena agrupa referências reais por símbolo circundante e recupera overview e local de definição. A consulta de declaração por regex com grupo em `hb_itemCopy` voltou ao corpo em itemapi.c. Ao pedir `hb_vmPlus[1]` depois de ver a ambiguidade, recuperou chamadas agrupadas da definição correta.

## 11. Casos de falha e limites

- A origem de SEEK é uma regra Harbour. A abertura de CH no clangd produz ruído de C e símbolos espúrios. O Serena tentou a estratégia certa de falhar sem servidor para PRG. Este contexto não resolveu o vínculo Harbour → `HB_FUNC` nem função chamada pela expansão.
- Encontrar `HB_FUN_DBSEEK` e pedir suas referências retorna no Serena, entre outros, `HB_FUN_HB_COMPILE` em `src/compiler/hbcmplib.c:199`. As duas funções compartilham a grafia do invólucro na seleção. Vínculo à macro compartilhada é uma explicação compatível com as respostas e com as posições do clangd. O falso positivo está comprovado. O mecanismo interno específico de seleção do Serena requer inspeção adicional para fechar a causa.
- `find_symbol("RDDFUNCS/seek")` falhou por diferença entre o typedef e a árvore de membros. Consulta por folha encontrou `_RDDFUNCS[1]/seek`, e implementation permaneceu vazio. O valor armazenado pelo ponteiro de função vem da tabela e do registro. Uma chamada indireta em execução precisa do driver selecionado.
- `hb_vmPlus` tem declaração e definição em `hvm.c`. A consulta simbólica Serena por nome simples informou ambiguidade. O nome com índice resolveu o caso, com dependência da ordem do overview.
- As 792 receitas resultaram em 769 caminhos enfileirados. Verificar um único perfil da VM perdendo a chamada em MT refuta a premissa de que armazenar variantes na mesma CDB produz automaticamente a união correta.
- O protocolo LSP retornou method not found em outgoingCalls. Anúncio da capacidade e teste de `--check` seriam controles insuficientes.

## 12. Alternativas identificadas

A tabela distingue exploração documental de ensaios. As páginas públicas foram consultadas durante a sessão para confirmar projeto, suporte declarado e modelo operacional. Versões de produtos candidatos só entram na decisão depois de uma prova de compatibilidade com os casos deste checkout.

| Família | Avaliação e custo de manutenção |
|---|---|
| Clang AST em lote | Testado com a CDB real. Clang 18 tipa inclusive os inicializadores de RDD. Extração por TU pode complementar o clangd para fatos bem delimitados. O processamento depende de schema do AST dump, do compilador, do perfil e de um adaptador pequeno. |
| SCIP, Sourcegraph e LSIF | `scip-clang` documenta C, C++ e CUDA sobre Clang, usa CDB e produz artefato SCIP local. Consultar via Sourcegraph requer infraestrutura adicional, que pode ser própria. LSIF aparece como linhagem anterior do indexador. SCIP é candidato para intercâmbio persistente entre projetos, depois de medir o benefício contra o LSP e testar o lado Harbour. [scip-clang](https://github.com/sourcegraph/scip-clang/blob/main/README.md) · [LSIF anterior](https://github.com/sourcegraph/lsif-clang/blob/main/OLD_README.md) |
| Tree-sitter e Universal Ctags | Gramática C incremental e local, MIT, útil para limites de blocos e estrutura superficial sem build. Exigiria gramática e consultas próprias para Harbour, com integração nativa para regras PP. Ctags mantido, GPL-2.0, é alternativa para inventário rápido de definições e aceita parsers personalizados. Isso não demonstra vínculos específicos ao perfil. [Tree-sitter C](https://github.com/tree-sitter/tree-sitter-c) · [Universal Ctags](https://github.com/universal-ctags/ctags) |
| Cscope e GNU Global | Ferramentas locais, voltadas a navegação C, com baixo custo de entrada. A página pública do Cscope é de um projeto antigo. GNU Global documenta parsers e integração com ctags. Em ambos o ganho incremental esperado é maior em ambientes onde clangd e CDB não estão disponíveis. [Cscope](https://cscope.sourceforge.net/) · [GNU Global e ctags](https://github.com/universal-ctags/citre/blob/master/docs/user-manual/use-global-backend.md) |
| Aider Repo Map e Repomix | Aider classifica candidatos por mapa de símbolos Tree-sitter. Repomix, MIT, empacota fontes para leitura. Podem melhorar descoberta iniciante ou transferência de contexto com diretórios limitados. Para este Core, incluir cópia integral ou mapa amplo concorre com a evidência precisa de PP e build. [Aider Repo Map](https://aider.chat/docs/repomap.html) · [Repomix](https://github.com/yamadashy/repomix) |
| CodeGraphContext, GitNexus, Codebase Memory MCP | Projetos com ferramentas MCP públicas e indexação local documentada. CodeGraphContext oferece CLI, banco e modos de observação, MIT. GitNexus oferece grafo baseado em Tree-sitter com C, instalação opcional de configuração e licença PolyForm Noncommercial. Codebase Memory MCP documenta grafo persistente, integração local e atualização orientada por mudanças, MIT. A documentação não demonstrou vínculos PP Harbour ou despacho de RDD, e cada grafo adiciona dependências e manutenção. Teste comparativo só tem valor com uma hipótese em mudanças entre módulos. [CodeGraphContext](https://github.com/CodeGraphContext/CodeGraphContext) · [GitNexus](https://github.com/nxpatterns/gitnexus) · [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) |
| GitHub Code Search e Copilot | Busca de símbolos baseada em Tree-sitter e índice semântico para o contexto do Copilot em modalidades documentadas. Usar serviços hospedados fica fora do perfil local deste experimento. O comportamento documentado da busca de símbolos do GitHub privilegia o branch padrão, diferente do branch experimental. [Code Search](https://docs.github.com/en/search-github/github-code-search/using-github-code-search) · [Indexação Copilot](https://docs.github.com/en/copilot/concepts/prompting-and-context/repository-indexing) |
| LSPs Harbour | A extensão APerricone possui cliente e servidor separados, definições e símbolos de workspace. A extensão juizmill documenta PRG/CH/HBX/HB, hover, definição e diagnóstico com parâmetros do compilador. Ambas merecem prova headless com as mesmas duas variantes PP e os casos multi-PRG/CH antes de adoção. A atualização do catálogo e a compatibilidade de plataforma precisam ser verificadas por release antes de fixar uma dependência. [APerricone](https://github.com/APerricone/harbourCodeExtension) · [juizmill](https://marketplace.visualstudio.com/items?itemName=juizmill.vscode-xharbour-lang) |
| Banco de grafos, vetores e busca híbrida | Um grafo local pode persistir fatos já validados e consultas multi-hop. A busca lexical ou vetorial pode apontar arquivos para investigação, com custo de atualização, armazenamento e avaliação. Recuperar uma ocorrência por similaridade é uma tarefa diferente de atribuir um destino válido para renomeação. Por enquanto arquivos JSON e um índice nativo já permitem testar o valor das relações. |

## 13. Inteligência especializada em Harbour

O Core já fornece mais que sintaxe. Há hooks nativos na gramática, no PP e no compilador, testes de paridade HRB, um modelo experimental de índices de projeto em `tests/ast`, e mecanismos de vínculo e origem estudados em `doc/ast/identity.md`. Reexecutei `tests/ast/check_hooks.py` com o parser Bison do próprio build. A suíte confirmou igualdade de HRBs instrumentados para seis projetos e 74 módulos, 179 chamadas entre módulos e 16.966 eventos de expressão sem nós opaque na amostra da suíte. A mesma execução demonstrou um rename de CH que compila e muda o comportamento, além das verificações de vínculo, seleção e incrementalidade. Os números são desta execução e o escopo é a suíte, sem extrapolação para código dinâmico arbitrário.

| Relação | Fonte de evidência preferida | Limite |
|---|---|---|
| FUNCTION/PROCEDURE → declaração e usos | Vínculos e eventos do compilador nativo, resolução por projeto e opções hbmk2 | Scopes, duplicidades, iteração incremental, destinos dinâmicos e externos |
| Harbour → HB_FUNC, HB_FUNC_STATIC e TRANSLATE | Símbolos originais, catálogos HBX/ANNOUNCE, C emitido, AST e símbolos linkados | Colisões em perfis, funções exportadas por tabela e nomes construídos dinamicamente |
| Comando → regra → chamada | PPT, PPO e hooks de origem de PP | Um token físico em CH pode expandir para papéis e destinos diferentes em módulos distintos |
| SELF_/SUPER_ → slot → implementação | Macros C, AST tipada de inicializadores, registro/herança e prova runtime | Alvos candidatos dependem da configuração e da área efetiva |
| Opcode → emissor e VM | Enum, gramáticas, emissão verbose/real C, casos do dispatch | Otimizações podem eliminar ou especializar o opcode observado |
| Estrutura e API → consumidores | Clangd, CDB por perfil, C AST e exports | ABI entre perfis e consumidores externos além do índice |
| Símbolo → testes e histórico | Teste mínimo, suíte, `git log -L` ou `git log -S` por entidade validada | O vínculo histórico é por texto ou linha, com problemas após renomes, geração e movimentações |

HBX é catálogo de ligação, com DYNAMIC/EXTERNAL, exemplos em `contrib/hbtip/hbtip.hbx` e gerador `hbmk2 -hbx=` em `utils/hbmk2/hbmk2.prg:16143`. Geração de dependências e perfil hbmk2 complementam a análise. O HRB informa forma portátil, símbolos e p-code. `-b` agrega informação de depuração, consumida por `src/vm/debug.c:92–98`. C emitido e HRB ajudam a validar vínculo materializado, enquanto a origem física precisa de eventos do compilador, especialmente em linhas provenientes de regras. APIs de compilação e carregamento em `src/compiler/hbcmplib.c` e `src/vm/runner.c` dão portas para sondas e introspecção.

Regex especializada tem custo baixo para triagem de `HB_FUNC`, exports e regras, com ambiguidades demonstradas para macros-reserva e aliases. Parser próprio e Tree-sitter fazem sentido para sintaxe incompleta, uso editorial e inventário, com custo de divergência da gramática e PP. Reusar o compilador e os hooks tem maior fidelidade para origem, escopo e vínculos, exigindo cuidado com Bison, perfis e cobertura de eventos. Instrumentar VM serve para confirmar alvo dinâmico numa execução e cobre somente a trajetória exercitada. Analisar o C gerado e combinar com Clang e testes liga as duas linguagens sem reconstruir a gramática Harbour. A combinação desses caminhos produz fatos com origem e nível de certeza que um agente pode consultar seletivamente.

## 14. Autoavaliação do agente

1. A informação mais difícil foi a identidade que atravessa simultaneamente uma transformação PP, um símbolo de VM e um ponteiro registrado em runtime.
2. As buscas de C2 e C5 exigiram mais triagem contextual. Muitas ocorrências eram cópias ou declarações parecidas, e a listagem dos flags do índice sem agrupamento acrescentava volume.
3. As relações mais trabalhosas foram registro do RDD via nome construído, herança e o perfil de carga da regra SEEK. A prova com `-u+` corrigiu a interpretação inicial.
4. Logs LSP verbosos ecoam arquivos abertos. Esses logs ficaram fora do ZIP. Imprimir símbolos de um parser ou de uma função com centenas de referências é caro para responder uma pergunta pequena.
5. `rg`, cdb.py, o cliente LSP e as sondas Clang/Harbour reduziriam esforço recorrente. Os scripts deixaram a comparação auditável sem reler o mesmo material.
6. WorkspaceSymbol exige filtrar correspondências aproximadas. O envelope adicional do Serena e suas referências para a macro compartilhada ampliaram o ruído.
7. `rg` funcionou melhor para nomes aproximados, arquivos CH, ramos inativos, condições, macros e comentários. Chega antes de um build quando apenas a localização inicial importa.
8. Navegação estrutural foi superior para distinguir chamadas C válidas de strings e agrupá-las por escopo, navegar até a declaração e consultar tipos.
9. Ao abrir o projeto seria útil ver revisão Git, perfil, raiz, versão do compilador, status e idade da CDB, saídas geradas e caminhos para testes.
10. As operações de maior valor são referências C compactas por perfil, macro → regra e origem, slot RDD → candidatos, opcode → emissor e VM e verificação de vínculos/HRB.
11. Despacho dependente de estado, nomes Harbour dinâmicos, macros e condicionais são propriedades da arquitetura. Uma análise estática precisa declarar as premissas e conservar candidatos.
12. Resolução de inclusão por aproximação, perder variantes duplicadas, limites de outgoingCalls e seleção de macro são lacunas da ferramenta ou configuração.
13. Persistir consultas e resultados com SHA, perfil e versão da ferramenta facilita revisão futura. `doc/ast/STATUS.md` e o diário existente já preservam o contexto do trabalho AST. O relatório e os scripts são a transferência deste spike.
14. É viável gerar mapa de subsistemas, inventário de exports, resumo de perfis e TUs, tabelas RDD e vínculos de opcodes com evidências e referências ao fonte.
15. O maior ganho provável está numa pequena interface de consulta sob demanda e no reuso dos observadores nativos, com leitura ampla só quando a questão exigir.
16. Eu disponibilizaria um diretório de build por perfil e operações unificadas por origem e certeza. Manteria GCC/Bison como controle e executaria as provas em árvore separada.
17. Adoção de uma ferramenta genérica não garante capacidade translinguagem. A presença de CDB, servidor e ferramenta MCP não assegura cobertura, correção nem economia de contexto.
18. A AST do Clang por TU para extrair inicializadores posicionais de função merece prioridade como complemento pontual. DBF nulo e CDX/SIXCDX são bons controles de regressão.

## 15. Arquitetura recomendada

O armazenamento inicial pode consistir em arquivos de build por perfil e resultados cacheados por revisão, comando e unidade. Cada resultado de consulta deve registrar origem física, origem gerada quando aplicável, perfil, nível de certeza e limite de resultados.

```mermaid
flowchart TD
    Q[Consulta local de leitura] --> T[rg e Git]
    Q --> L[clangd e CDB por perfil]
    Q --> H[Compilador, PP e hooks Harbour]
    L --> A[AST Clang para tabelas e macros específicas]
    H --> P[PPO, PPT, vínculos e HRB]
    T --> E[Resposta compacta com fonte e perfil]
    L --> E
    A --> E
    P --> E
    E --> V[Prova em build ou executável isolado]
```

O núcleo pode ser invocado pelo shell enquanto o contrato estiver mudando. Um adaptador MCP de leitura pode reaproveitar o mesmo núcleo se o SPIKE 02 mostrar ganho na interface e viabilidade no transporte suportado do cliente.

## 16. Procedimento reproduzível

O ZIP inclui o código completo dos scripts. Bash, GNU time, Python 3, Git, Make, GCC, Clang, Bison e M4 são pré-requisitos do fluxo principal. `INTERCEPT_BUILD` e `CLANGD` podem apontar para executáveis extraídos localmente. Em Ubuntu 24.04, os pacotes usados estão em `results/packages.txt`. Para uma instalação isolada equivalente, baixe os pacotes Ubuntu com `apt-get download` em um diretório vazio sob /tmp, extraia com `dpkg-deb -x` em uma subpasta e aponte `LD_LIBRARY_PATH` para seu `usr/lib/x86_64-linux-gnu`. Se extrair clangd em árvore incompleta, coloque abaixo do prefixo dele o recurso `lib/clang/18` do Clang do sistema. Na prova foi criado um link para `/usr/lib/llvm-18/lib/clang/18`. Confira com `clangd --version` e `ldd`.

```bash
# No diretório extraído do ZIP. Use os paths isolados se necessário.
INTERCEPT_BUILD=intercept-build-18 CLANGD=clangd-18 \
  bash reproduce.sh /caminho/do/checkout
# Use o diretório de execução exibido pelo script.
bash reproduce-serena.sh /tmp/harbour-spike01-replay.XXXXXX \
  /caminho/serena /caminho/python-da-venv /caminho/clangd
```

Para restaurar o Serena isolado, clone `https://github.com/oraios/serena.git` no tag `v2.1.0` e confira `git rev-parse HEAD`. Com diretórios privados de uv, `uv tool install --python /usr/bin/python3 --no-managed-python /caminho/do/clone` reproduz o método inicial. Para fixar também dependências, use `--constraint /caminho/serena-requirements.txt` no mesmo comando. Se a máquina usar restrições equivalentes às observadas, rode primeiro `mcp_handshake.py` com o Python da instalação. Ative `SPIKE_TRY_MCP=1` no script Serena para a prova de transporte em ambiente que o suporte. A rota nativa e a rota ajustada continuam úteis sem esse passo. O relatório e os scripts guardam `.yml` locais, protocolo, âncoras e comandos. O fluxo principal e a rota Serena nativa foram reexecutados em segunda árvore limpa. A repetição preservou as 143 referências em ambas as ferramentas. A rodada MCP foi validada separadamente na primeira árvore.

As sondas complementares foram `harbour kit/cycle.prg -q0 -gd -i<source/include> -ocycle_deps` e `hbmk2 <source/utils/hbtest/hbtest.hbp> --hbinfo`, com os executáveis gerados no PATH. Para o inventário de checkout execute `python3 inventory.py /caminho/do/checkout`. As sondas de comparação em `rdd_ast.py` e `vm_profile.py` usam a CDB efetivamente capturada. A saída híbrida lê os resultados, a pasta das sondas e suas evidências da prova aquecida.

## 17. Custos, benefícios e eficiência econômica

O build e a captura iniciais ficaram abaixo de 20 s. Um servidor clangd aquecido reutilizou a CDB e o índice em disco, com consulta isolada de referências de ordem de milissegundos após o preparo. A principal fonte de economia é manter o servidor disponível e retornar apenas símbolos, locais e pequenos trechos. A instalação e operação do Serena adicionam resolução de dependências, cache, schema MCP e requisitos do transporte. A capa traz conveniência de agrupamento e comandos úteis, mas seu retorno numa consulta com macro pode gastar mais análise que o caminho textual e estrutural combinado. Os detalhes dos custos e condições estão nas seções 6–9.

- Identidade do agente disponível na sessão: Codex baseado em GPT-6. O SKU/alias efetivo no cliente, o esforço de raciocínio e a confirmação da seleção Astra Leve não foram expostos em telemetria desta sessão. Execução em uma sessão, sem mudança de modelo ou esforço e sem subagentes.
- Tempo medido do início do diagnóstico local ao fechamento do relatório: 22 min 32 s de parede, incluindo escrita, tentativas de transporte e reprodução. A leitura inicial da especificação antecedeu o cronômetro.
- Tokens de entrada, tokens em cache, tokens de saída e créditos consumidos: indisponíveis para auditoria nesta superfície. Nenhuma API paga externa foi usada. Tempo de execução dos comandos e bytes de resposta foram medidos separadamente.
- Chamadas instrumentadas por rodada: 16 buscas `rg` no corpus completo, 173 consultas de navegação por rodada LSP, 40 chamadas de ferramenta MCP mais handshake/listagem, seis chamadas nativas no controle ajustado. O total de invocações da interface de ferramentas e de arquivos efetivamente lidos pelo agente não foi instrumentado. A tabela da seção 5 registra arquivos com hits, e os JSON de LSP registram os 12 documentos abertos. O inventário leu os 4.187 arquivos por script e devolveu agregados.
- A leitura integral obrigatória de `SPIKES.MD`, as passagens de código para validar ligações e os resultados web foram custos de contexto. Logs de build e LSP, AST bruta de arquivos grandes e inventário completo permaneceram em disco. O relatório usa bytes brutos de subprocesso ou corpo JSON-RPC como métrica separada de contexto, sem conversão para tokens.
- A automação barata inclui captura e validação de CDB, consultas fixas, inspeção de contagens, diferenças entre posições, classificação de warnings e reprodução das sondas. O próximo agente pode receber evidências compactadas e inspecionar o bruto somente se uma hipótese falhar.
- A revisão de maior esforço se justifica em atribuição de identidade através de macros C com token paste, união de perfis com variantes mistas no índice e ligação de origem física CH com semântica de projeto e despacho dinâmico. O problema do transporte MCP também merece revisão focal se o custo de compatibilidade bloquear uma integração desejada. A diferença sandbox/externo é conhecida. Determinar a syscall ou a camada que causa a divergência exige outra sonda.

## 18. Alterações e remoção

Foram criados o ambiente principal sob `/tmp/harbour-spike01` e uma segunda árvore de reprodução sob `/tmp/harbour-spike01-replay.*`. As árvores guardam fontes arquivados, produtos, CDB, pacotes extraídos, venv uv, caches, projetos Serena, logs, clientes e sondas. Os servidores LSP usados nas rodadas concluídas foram encerrados e a tentativa nativa assíncrona sem progresso foi interrompida. A aprovação de rede foi restrita a downloads públicos. A rodada MCP autorizada fora da sandbox usou stdio, telemetria desligada e a cópia isolada.

O ZIP inclui relatório, scripts, configurações de experimento e resultados escolhidos. Para liberar espaço, copie os dois entregáveis para o destino desejado e remova os diretórios experimentais privados em /tmp. O checkout, produtos locais prévios e configuração Codex foram preservados. Não houve commit, push nem PR. A verificação final confere status, HEAD e o SHA-256 de todos os arquivos rastreados contra o começo da execução.

## 19. Questões em aberto

- Quantos vínculos adicionais de código real entram ao juntar perfis da VM, Windows e contrib com proveniência? Um cache por CDB é suficiente para isolar a indexação dos perfis?
- Qual ancoragem exata do Serena produz os falsos positivos de HB_FUNC e como a seleção MCP pode evitá-los de forma geral sem depender de um nome concatenado?
- Quais APIs dos LSPs específicos de Harbour sobrevivem a CH compartilhado, regras sobrecarregadas, novo token sintético e resolução de projeto com várias PRGs?
- Como mapear a identidade entre o objeto C gerado, o símbolo público, a origem física e o perfil quando o RDD é registrado por código de aplicação?
- Como atualizar o índice direcionado e invalidar resultados quando mudam regras ou headers de uso amplo, cobrindo as variantes relevantes?
- Como obter custo de modelo e tempo por tarefa em um ensaio controlado da interface de agente?

## 20. Recomendação para o SPIKE 02

Compare a prática atual `rg` + leituras com um cliente LSP de longa duração que devolva poucas localizações tipadas por consulta. Acrescente duas operações experimentais de valor específico, `slot RDD → candidatos por perfil` usando Clang AST e `comando Harbour → origem e destino` usando hooks/PP. Use o mesmo commit ou declare mudanças e forme um conjunto inédito com casos de controle negativos, incluindo dois perfis para uma mesma VM, um driver com slot herdado e um CH compartilhado em mais de um PRG. Pré-registre as relações esperadas com um revisor independente e embaralhe a ordem entre abordagens. Compare tempo até evidência suficiente, bytes que chegaram ao modelo, erros por relação, tempo de atualização e custo de manter o perfil. A exposição via MCP merece um subteste de transporte e tamanho de resposta quando o cliente disponibilizar o servidor sem contornar as restrições de produção. Esses dados permitem decidir sobre adoção ou investimento em indexador persistente.

## 21. Registro de evidências

| Artefato | Como verificar |
|---|---|
| `results/inventory.json`, `results/baseline.json`, `C1-*.txt` a `A6-*.txt` | Extensões, contagens, comandos e hits antes da inteligência estrutural |
| `results/build.time`, `cdb.json`, `vm-profile.json`, `packages.txt` | Tempo, cobertura, flags, variantes, hashes dos pacotes e referência exclusiva do perfil MT |
| `results/lsp-cold.json`, `lsp-warm.json`, `summary.json` | Requisições, respostas, capacidades, avisos, progresso e posições do LSP |
| `results/serena-mcp.json`, `serena-tools.json`, `serena-tuned.json` | Schema, conteúdo MCP, erros, referências por contexto, controle de exclusão e teste de memória |
| `results/minimal-mcp*.txt`, `mcp-protocols.txt` | Controles mínimos de handshake e de protocolos |
| `results/rdd-ast.json`, `selected-logs.txt`, `hybrid.jsonl` | Tabelas tipadas, objetos compilados e respostas compactas |
| `results/probes/`, `native-hooks.txt` | Resultados de runtime, PPO/PPT, C gerado, layout e paridade de HRBs |
| `results/integrity.txt`, `results/replay.txt` | Cotejo da árvore original e reexecução dos procedimentos |

As referências primárias externas estão nas seções 4, 7, 8 e 12. A referência geral sobre opções, interfaces e compatibilidade Harbour é a documentação oficial do projeto. Os pontos de fonte e linha das conclusões foram conferidos no SHA fixado, e os artefatos usam posições 0-based quando o protocolo assim especifica. [Harbour Reference Guide](https://harbour.github.io/doc/harbour.html)

## 22. Handoff para revisão independente

- **Comprovado.** A CDB do build isolado representa as receitas reais, o LSP navegou por símbolos C e gerados, e a análise AST recuperou a associação posicional de tabelas RDD. A combinação PP, C e runtime explica SEEK com DBFCDX. As sondas de item, adição e GC reproduziram o comportamento previsto. Serena respondeu via MCP fora da sandbox e pelo núcleo nativo dentro dela.
- **Refutado para este perfil ou exemplo.** Que um índice C sozinho cubra o caminho SEEK, que `implementation` LSP resolva os slots testados, que variantes repetidas na CDB entreguem automaticamente a união de referências, e que o Serena sempre reduza bytes ou conserva a identidade quando parte de `HB_FUNC`. Os resultados de C2 são âncora para ganhos reais e C1/A2 para falsos positivos.
- **Em aberto.** Perfil alternativo completo, causalidade fina do transporte, precisão de LSP Harbour em CH compartilhado, ganho de produtividade cego e referências externas/dinâmicas. A ausência de resposta num ramo inativo deve ser lida com o perfil da consulta.
- **Decisões sustentadas.** Manter `rg`, usar CDB medida para consultas estruturais C e reutilizar PP, compilador e hooks para Harbour. Adotar resultados compactos e distinguir entidades por posição, perfil e proveniência.
- **Experimentos a evitar sem hipótese nova.** Repetir C2 como demonstração isolada, reindexar o checkout inteiro só para verificar que o servidor iniciou, ou substituir as provas dos RDDs por contagem de ocorrências. Se reexecutar, use o caso como controle e acrescente um discriminante.
- **Reuso.** Use `reproduce.sh`, `lsp.py`, `cases.json`, `mcp_probe.py`, `rdd_ast.py` e `vm_profile.py`. Conferir os bytes brutos e a posição de origem antes de atribuir ganhos econômicos ou declarar um falso negativo. O transporte MCP precisa respeitar o ambiente permitido e o cliente precisa fixar a raiz e o perfil.
- **Recomendação independente.** Priorizar a prova de um cliente local de leitura com saídas curtas sobre o conjunto existente de ferramentas. Tratar a escolha de interface MCP, um grafo persistente e um LSP Harbour adicional como decisões dependentes de novos experimentos, com critérios de ganho explícitos.
