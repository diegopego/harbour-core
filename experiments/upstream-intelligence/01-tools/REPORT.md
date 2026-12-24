# Spike 01 — ferramentas no Harbour oficial

## Resumo executivo

**Use Git e rg para localizar candidatos, clangd com receitas reais para
vínculos C e as saídas do Harbour oficial para verificar expansão, emissão e
execução.** Essa combinação resolveu as perguntas discriminantes com o
menor custo de implantação entre as opções que demonstraram o mesmo fato.
Para cruzar PRG e C, siga o símbolo emitido e valide o despacho com Clang
AST ou GDB, conforme o ponto da cadeia.

No C, o clangd encontrou 143 posições de referência a `hb_itemCopy` na VM
simples e 145 na MT. As duas posições adicionais correspondem a código
condicional. No Harbour, o servidor APerricone acertou candidatos simples,
mas devolveu dois destinos para uma chamada que o compilador resolveu
para a função estática. Também devolveu uma referência física para o
argumento duplicado que o compilador emitiu duas vezes. O Serena encontrou
`HB_FUN_DBSEEK` pelo próprio nome e retornou as mesmas 143 posições no
perfil C simples, com mais contexto e uma resposta maior.

A reprodução usou um segundo export oficial e uma cópia apenas dos scripts e
fixtures do spike. Verificou 1.600 blobs, compilou o core, passou **5.033
testes de hbtest**, repetiu as fixtures, as consultas Clang AST, a navegação
LSP, a pilha de GDB e as consultas Serena ST. [Resultados compactos](results/)

## Base, ferramentas e controles

Base `4b1fbdf964b8520ccd3a03d710512e50df682f53`, Linux x86-64,
GCC 13.3.0, GNU Make 4.3, Clang/clangd 18.1.3, GDB 15.1,
Git 2.43.0, ripgrep 14.1.0, Python 3.12.3 e Node 24.18.0. O build
usou `HB_PLATFORM=linux HB_COMPILER=gcc HB_BUILD_CONTRIBS=no
HB_BUILD_DYN=no HB_BUILD_VERBOSE=yes` e oito jobs. O compilador e hbmk2
vieram de `source/bin/linux/gcc/` em cada controle. O wrapper chama
`/usr/bin/gcc` e registra os argumentos das compilações concluídas no
build. A comparação de perfil separa as receitas da VM com `-DHB_MT_VM`
das da VM simples, preservando as receitas externas à VM. A VM foi
compilada de forma agregada, por `hvmall.c`. [Makefile da VM](../../../src/vm/Makefile)
· [Perfil MT](../../../src/vm/vmmt/Makefile) · [Opções oficiais](../../../README.md#how-to-build)

As receitas capturadas mantiveram diretórios de trabalho, fontes C geradas
dentro do export e includes locais ou de `/usr/include`. O script verifica
a existência e a raiz desses caminhos. As duas bases tinham 665 e 664
receitas e mantiveram caches separados, um ao lado de cada banco. Abrir
`itemapi.c` diretamente faz o clangd inferir uma receita, pois esse arquivo
entra na unidade agregada via include. As ausências de perfil foram
comparadas com a unidade real pré-processada pelo GCC. Bibliotecas
alternativas compiladas, como nulsys, continuam no universo da base C,
mesmo quando o executável da fixture liga o RDD real.

`hbtest` rodou no perfil produzido pelo build e cobriu as 5.033 chamadas
da sua suíte. O conjunto tem cobertura limitada por esse perfil Linux e
pelas bibliotecas produzidas. A discriminação ST/MT veio das receitas e
dos dois executáveis da fixture. Testamos `-p`, `-p+`, `-gd`,
`-gc3`, `-gh` e `-s -ge1`. O `-gd` incluiu `shared.ch`, o
diagnóstico E0020 saiu com arquivo e linha e o HRB com magic
`c0 48 52 42 02 00` rodou via `hb_hrbRun`. A execução HRB precisa dos
símbolos externos na VM hospedeira, como `QOUT` e `HB_MTVM` neste caso.
O upstream também oferece `hbpp`, `__PP_PROCESS`, `__PP_ADDRULE`,
`HB_COMPILEBUF` e `HB_HRBGETFUNLIST`. Inspecionamos essas APIs no
fonte e exercitamos hbpp e o carregamento HRB. A execução autônoma de
hbpp com `-u std.ch` produziu SEEK com dois argumentos, enquanto o
compilador produziu três com a variante `HB_EXTENSION`. Capture o perfil
do compilador quando a expansão for usada como evidência.
[Compilador](../../../doc/en/compiler.txt) · [PP em runtime](../../../src/pp/pplib.c)
· [API de compilação](../../../src/compiler/hbcmplib.c) · [HRB](../../../src/vm/runner.c)

## Matriz de tarefas e evidências

Todas as posições abaixo são da base indicada ou das fixtures desta pasta.
O campo “desconhecido” designa fatos que a saída da ferramenta, isoladamente,
não demonstrou.

| Tarefa | Git, rg e leitura | Ferramenta e oráculo | Limite observado |
| --- | --- | --- | --- |
| 1. `hb_itemCopy` | Definição em `src/vm/itemapi.c:1663`, declaração em `include/hbapiitm.h:161`. A string em `itemapi.c:1668` é falso positivo textual. | Hierarquia do clangd retorna a implementação. Referências ST e MT confirmam, por exemplo, `hb_itemReturn` e `hb_itemCopyToRef`. Só MT retorna `hvm.c:955` e `thread.c:1253`, em `hb_vmThreadQuit` e `HB_FUN_HB_THREADSTART`, respectivamente. A consulta de controle na string não retorna referência. O GCC com a receita de `hvmall.c` confirmou a presença da segunda chamada apenas em MT. | A consulta de definição na própria implementação apontou para a declaração. Abrir a posição inativa de `thread.c` em ST ainda deu um candidato por receita inferida. Use a referência no índice e a unidade real para provar atividade. |
| 2. `SEEK` | A regra está em `include/std.ch:347`. `src/rdd/dbcmd.c:708` exporta `DBSEEK` e invoca `SELF_SEEK` na linha 719. O macro em `include/hbapirdd.h:826` carrega `lprfsHost->seek`. | PPO mostra `dbSeek`. C emitido referencia `HB_FUNCNAME( DBSEEK )`. Clangd acha a definição do macro. Clang AST liga o campo a `hb_ntxSeek` em `ntxTable`, a nulo em `dbfTable` e a `hb_waUnsupported_BVB` em `waTable`. GDB confirma ambos os destinos, com `HB_FUN_DBSEEK` no frame chamador. | Clang AST inspeciona o inicializador. `hb_rddInheritEx` em `workarea.c:2488` copia a tabela base e substitui entradas não nulas. O alvo efetivo depende da área em execução. `DBFNTX found` e `DBF error 30` verificam os dois casos. |
| 3. `HB_FUN_DBSEEK` | O nome completo aparece em `src/harbour.def:115`. `HB_FUNC` concatena o prefixo em `include/hbdefs.h:1672`. | Clang AST encontrou definições distintas `HB_FUN_DBSEEK` e `HB_FUN_DBSKIP` em `dbcmd.c:708` e `:847`. `workspace/symbol` devolveu os dois nomes exatos nas consultas correspondentes e também candidatos como `HB_FUN___DBSEEK`. Serena apresentou `HB_FUNC[25]/HB_FUN_DBSEEK` e `HB_FUNC[32]/HB_FUN_DBSKIP`. | A consulta posicional no argumento do macro, inclusive no uso em `dbnubs.c:51`, não retornou definição ou referências. A expansão de `HB_FUNC_TRANSLATE` demonstra a chamada da função original. O índice de nomes não enumera a cadeia Harbour. |
| 4. Homônimos e CH | [main.prg](fixtures/main.prg) chama `Choice()` nas linhas 4 e 5 e declara a função estática na linha 13, sob `LOCAL_CHOICE`. [other.prg](fixtures/other.prg) declara a pública na linha 1. [shared.ch](fixtures/shared.ch) expande `PICK LOCAL`. | No perfil com a define, C gerado contém `HB_FUNC_STATIC( CHOICE )` e o executável imprime `choice=static` e `shared=static`. Sem a define, C pede o externo e ambos imprimem `public`. O uso no outro módulo sempre imprime `public`. O LSP encontrou corretamente o uso interno de `other.prg:5`, mas apresentou os dois destinos para `main.prg:4` e nenhum para `PICK LOCAL`. | A referência LSP à pública incluiu também `main.prg:4`, incorreta no perfil local. A linha da regra CH é candidata física compartilhada pelos perfis. |
| 5. `IIF` constante | `Removed()` está escrito em `main.prg:7` e o LSP aponta para `other.prg:7`. | PPO ainda contém a chamada. O compilador rejeita um ramo constante malformado em [rejected-call.prg](fixtures/rejected-call.prg), e o código em `src/common/expropt2.c:1989` mostra a redução que elimina o ramo. A emissão de `main.prg` contém apenas o literal `constant=kept` nessa posição. O controle [variable.prg](fixtures/variable.prg) emite a referência a `REMOVED`. | A resolução semântica da ocorrência eliminada antes da emissão é desconhecida na interface observada. O LSP localizou a declaração pelo texto e incluiu o ramo eliminado nas referências físicas. |
| 6. PP duplica argumento | Uma chamada de `Number()` escrita em `main.prg:8`. | PPO contém duas chamadas no mesmo comando, C emite dois pushes da mesma entrada de símbolo e a execução dá `duplicate=6`. A fixture `single.prg` produz uma chamada. PPT mostra a regra e a expansão na linha de origem. O LSP devolveu uma posição da chamada física e uma da declaração. | O identificador físico na chamada oferece um único intervalo editável. PPO/PPT não expõem um mapa por token de cada cópia para o intervalo físico. A associação feita na fixture vem da regra visível, com uma única origem deliberada. |
| 7. Nome recebido em execução | `cName` é parâmetro declarado em `main.prg:3`, passado para `hb_ExecFromArray` na linha 9. | O LSP encontra o parâmetro. A matriz antes/depois da troca em cópia privada é `antigo found / novo missing` → `antigo missing / novo found`. A guarda testa o símbolo via `HB_ISFUNCTION`. | O nome concreto é um valor em runtime. A definição de `cName` e o nome fornecido ao processo são fatos diferentes. A renomeação da declaração não preservou por si só os chamadores que fornecem o nome antigo. |
| 8a. Função exportada no core | Em `f363d963a7`, `hb_fsCloseNonStdHandles` tornou-se pública. `rg` mostra cinco linhas, incluindo um ramo inativo. | Nos dois perfis o clangd achou a declaração, a hierarquia identificou a implementação em `hbproces.c:353` e as chamadas em `filesys.c:1118` e `hbproces.c:867`. O GCC pré-processou a receita de `hbproces.c` com uma chamada ativa. | A chamada escrita em `hbproces.c:446` pertence à variante `HB_PROCESS_USEFILES`. Sua ausência aqui se explica pelo perfil. |
| 8b. Mesmo PRG, VM distinta | [profile.hbp](fixtures/profile.hbp) aplica filtros `{st}` e `{mt}`, com a mesma chamada `hb_mtvm()` em `profile.prg:2`. | `hbmk2 -st profile.hbp` produz `st`. `hbmk2 -mt profile.hbp` produz `mt`. O trace de linkagem escolhe `libhbvm` e `libhbvmmt`. A implementação em `thread.c:2746` testa `HB_MT_VM`. | O servidor Harbour retornou uma referência física e nenhuma definição. O resultado depende da VM ligada, mesmo sem diferenças no PRG. |

O clangd anunciou hierarquia de chamadas. `incomingCalls` retornou 98
chamadores agrupados no perfil ST e 100 no MT para `hb_itemCopy`.
`outgoingCalls` retornou JSON-RPC `-32601`. GDB capturou o caminho de
`hb_vmProc` até as funções RDD. A política do sandbox comum bloqueou
`ptrace`, e a prova usou execução autorizada fora dele. [Navegação](results/navigation.json)
· [Fatos Clang](results/clang-facts.json) · [Execução](results/native.txt)

## Candidatos e risco de drift

| Ferramenta | Estado do teste e risco |
| --- | --- |
| Harbour e hbmk2 oficiais | Operacionais nesta revisão. PPO e PPT seguem as opções, includes e regras daquela compilação. A diferença medida de hbpp autônomo mostra o risco de tratar uma expansão fora do perfil como definitiva. |
| clangd e Clang AST | Operacionais com receitas do GCC. O risco é divergência de flags, extensões entre compiladores e unidade inferida para arquivos incluídos. O AST do Clang interpretou inicializadores usando os tipos e argumentos do build. [Comandos de compilação](https://clangd.llvm.org/design/compile-commands) |
| Serena `2.1.1.dev0` | Operacional sobre o mesmo clangd e banco ST. Seleciona o símbolo por nome e agrupa referências por função com trechos. O risco de drift vem do clangd e da tradução entre nomes e símbolos no adaptador. O stdio não respondeu ao handshake com dois clientes nesta instalação. HTTP no loopback com o SDK 2.2.0 completou as consultas. Foi necessário explicitar `ls_path` para usar o clangd já instalado no controle. [Configuração](https://oraios.github.io/serena/02-usage/050_configuration.html) |
| APerricone `harbour-lang-server 0.6.0` | Operacional via Node IPC. O scanner `Provider` em JavaScript mantém regex, listas de símbolos e regras próprias de escopo. `onDefinition` filtra por nome e arquivo. `onReferences` combina tipo estimado e nome. O código do servidor e os controles de CH, `#ifdef` e IIF demonstram onde esse índice pode divergir. A ponte mede o servidor, sem o cliente VS Code nem suas tarefas de diagnóstico. [Servidor fixado](https://github.com/APerricone/harbourCodeExtension/tree/c61f5c363f4b0ef403bbfd8b2ff21158d8be17d1/server) |
| Extensões Harbour e xHarbour | Triagem documental. A extensão de juizmill declara origem no servidor APerricone, diagnósticos por compilador e regras adicionais de aliases. Isso permite confirmação pelo compilador e mantém um índice de editor com risco de regras e perfis divergirem. Harbour Intellisense declara análise de rotinas e diagnósticos configuráveis. As versões operacionais dessas duas extensões não foram verificadas. [vscode xHarbour](https://marketplace.visualstudio.com/items?itemName=juizmill.vscode-xharbour-lang) · [Harbour Intellisense](https://marketplace.visualstudio.com/items?itemName=LuanNicolodi.harbour-intellisense) |
| Universal Ctags 5.9.0 | Sondado em C. Identificou `hb_itemCopy` e registrou as declarações `HB_FUNC( DBSEEK )` como tags `HB_FUNC`. A build consultada não listou Harbour, Clipper ou xBase. O parser de tags é uma aproximação, com drift em macros, perfis e vínculo. [Ctags](https://docs.ctags.io/en/latest/man/ctags.1.html) |
| GNU Global e cscope | Triagem documental. Bons candidatos a localização C persistente. O conjunto padrão de linguagens do Global não lista Harbour. O parser aproximado do cscope e os plugins de tags podem divergir do build em condicionais e macros. [Global](https://ftp6.gwdg.de/pub/gnu/www/savannah-checkouts/gnu/global/globaldoc.html) · [cscope](https://cscope.sourceforge.net/) |
| Tree-sitter | Triagem documental. A geração de parser exige uma gramática. A pesquisa não identificou gramática Harbour mantida e ligada à revisão oficial. Mesmo uma gramática funcional precisaria de PP, perfis e resolução para responder às sondas semânticas. [Tree-sitter](https://tree-sitter.github.io/tree-sitter/creating-parsers/1-getting-started.html) |
| SCIP e busca semântica local | Triagem documental. SCIP pode serializar navegação C com scip-clang, condicionado às receitas. A pesquisa não encontrou indexador Harbour que consuma fatos do compilador oficial. Busca semântica local pode priorizar trechos relevantes, com risco de confundir homônimos e código inativo. Sua utilidade para essas perguntas depende de validar cada candidato. [scip-clang](https://github.com/sourcegraph/scip-clang) · [Indexadores SCIP](https://sourcegraph.com/docs/code-navigation/how-to/index-other-languages) · [Bloop](https://github.com/BloopAI/bloop) |

## Custo e interpretação

| Prova | Implantação observada | Consulta fria e quente | Volume e interpretação |
| --- | --- | --- | --- |
| `rg hb_itemCopy` | Disponível na sessão | 5,56 ms para uma busca | 151 linhas e 12.400 bytes brutos. Exige inspeção de condicionais, definições, strings e comentários. |
| Build e captura GCC | 17 s no primeiro build e 18 s na reprodução | `hbtest` mediu cerca de 0,02–0,03 s de execução | Logs completos ficam no controle. A saída de três linhas preserva contagem, falhas e total. |
| clangd ST e MT | 5,77 s por perfil na reprodução, incluindo espera até estabilidade. Pacotes e bibliotecas extraídos à parte | A primeira consulta levou 109–119 ms e retornou 5–6 posições. Aquecida, 1,78–1,83 ms | 29.285 e 29.687 bytes brutos nas referências estáveis. O resumo para o agente usa as duas posições diferenciais e as contagens. É preciso identificar receitas inferidas e validar amostras. |
| Clang AST para `seek` | Reutiliza receitas e headers do build | Aproximadamente 40–72 ms por processo na primeira amostra | Aproximadamente 2 MB nos JSON das três tabelas. O relatório extrai nome, slot ordinal e casts. Interpretação da herança exige leitura de `hb_rddInheritEx` e controle em execução. |
| Servidor Harbour | npm reportou 8 s para instalar dependências públicas. Na reprodução, abertura e estabilidade levaram 2,19 s | 12,96 ms na primeira consulta de referências da fixture, 0,75 ms na última repetição | 231 bytes no pacote de uma referência. Duas localizações de definição ainda exigem conferir o perfil pelo compilador. |
| Serena ST | Instalação separada do pacote e adaptador. Handshake HTTP e lista de ferramentas em 841 ms na amostra bem-sucedida | Primeiro `find_symbol` em 237 ms, os dois seguintes em 96–102 ms. Primeira consulta global de referências em 4,69 s, incluindo aquecimento | 85.142 bytes serializados pelo SDK para a consulta global e 143 posições em 20 arquivos. O texto de cada consulta e a amostra compacta constam em `serena.json`. Apresenta contexto pronto por função. |

As amostras representam uma sessão e uma máquina, com aprendizados
reutilizados entre casos. Tempos frios de referência no clangd antecedem o
fim da indexação. Os scripts exigem a indicação de conclusão do índice e
três repetições estáveis, sem tomar a contagem como prova de completude.
No servidor Harbour, a estabilidade é observada só nas respostas
selecionadas. Volumes de LSP referem-se aos payloads JSON. O volume
Serena refere-se ao objeto de resposta serializado pelo SDK e ao texto
do resultado, com métricas próprias. Os trechos e as tabelas publicados
são o resumo apresentado ao agente. Tempo de interpretação, tokens e
créditos cobrados ficaram indisponíveis. `GPT-6.2 Sol`, esforço Medium,
velocidade Standard e ausência de subagentes foram declarados pelo
operador. A execução confirmou uma sessão sem subagentes e não expôs
telemetria independente de modelo, esforço ou velocidade.

## Como usar no Codex hoje

Nesta sessão, Git, rg e subprocessos locais estavam invocáveis. O
inventário de ferramentas não expôs LSP, clangd ou Serena como ferramentas
nativas. O CLI 0.180.0 ofereceu `codex mcp` para configurar servidores
externos. A prova Serena usou um cliente MCP local e a prova clangd usou
um cliente LSP pelo shell. [Documentação MCP do Codex](https://developers.openai.com/codex/mcp)

```sh
rg -n '\bhb_itemCopy\b' src/vm include
rg -n 'SEEK|DBSEEK|SELF_SEEK' include/std.ch src/rdd/dbcmd.c include/hbapirdd.h
lab=experiments/upstream-intelligence/01-tools
"$lab/scripts/build.sh" .upstream-01-example
"$lab/scripts/native.sh" .upstream-01-example
python3 "$lab/scripts/clang-facts.py" .upstream-01-example
```

Use [os comandos de navegação](README.md#navegação-por-subprocesso)
quando for preciso provar vínculo C em mais de uma unidade ou perfil.
Para PP, use o próprio Harbour com os includes e defines da chamada real.
Para Harbour, compare PPO com C/HRB e execute os casos relevantes nos
perfis alvo. Para uma passagem PRG/C, siga a entrada `HB_FUNCNAME` do C
emitido. Se a chamada atravessar uma tabela ou receber o nome em runtime,
observe o ponto de despacho com uma fixture de execução.

O próximo experimento deve verificar a primeira fronteira em que se perde
proveniência editável. Use uma única regra de CH com duplicação e dois perfis,
compare uma sequência de tokens e posições antes e depois da expansão com o
C emitido e exija revalidação após uma edição na origem. Se a informação
continuar inacessível por PPO/PPT, formule a menor observação nativa capaz
de expor origem e identidade antes da redução, com um controle de que o
emissor permanece equivalente.
