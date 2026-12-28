# HBCI · Ciclo 12 · Diagnósticos e adoção gradual

A CLI instalada explica recusas de propostas e audita chamadas físicas de um nome escolhido. A política externa decide se uma ocorrência nova impede a entrega. A classificação separa o que o compilador observou das lacunas que impedem certificar cobertura. O build tradicional continua independente do HBCI.

Diego declarou GPT-6.3 Astra, esforço Light, velocidade Standard e execução sem subagentes. Configuração declarada, sem aferição do modelo. Base local e remota experiment/hbci-71-75-refactor em 912bb41468b09639ddd5e37c256c18c5c5b605fc. Destino único experiment/hbci-76-80-diagnostics. A versão da raiz em HEAD inicial e a SPEC do 11 tinham blob c936eafcbbca0d2634de9a5276aa083b08f3995c. O primeiro commit fc8a69e601 registra SPIKE-MAIN.md e SPEC.md com o mesmo blob ee95ff7c9d8ee62949bf2426557f94724e7c4d13. Reprodução anterior aprovada e adulteração recusada. Plano e mapa preservados.

## Aceite

| Etapa | Classificação | Resultado e fronteira |
|---|---|---|
| 76 | Completo no recorte | [Causas e árvore](results/class.json). Macro 40, variável não lexical e lacuna 104 distintas. F0029 só sem C53. Mesma linha com duas alternativas preservadas |
| 77 | Completo no recorte | [Ocorrências](results/migration.json). Identidades estáveis após deslocamento e reordenação de funções. Duplicação e remoção ambígua exigem revisão. Cliente anterior recompilado |
| 78 | Completo no recorte | AB → AC manteve duas chamadas. A correspondeu, B saiu, C entrou. Alteração de include transitivo invalidou a exceção. Coleta limpa concordou. E0020 impediu usar o estado anterior como atual |
| 79 | Completo no recorte | [Matriz](results/levels.json). Quatro níveis, aviso W0003 e produto preservados. Erros de configuração, ferramenta e cobertura separados |
| 80 | Completo no recorte | Dois PRGs e um CH no HBP misto. Adesão de ShowCost sem editar Main. Perfil real intl e rollback conferidos. Descoberta independente pendente |

## Evidência por perfil

| Perfil e receita | Denominador | Resultado |
|---|---|---|
| local e shadow, PRG direto gc0 | 1/1 cada | Mesmo local.prg. nTotal disponível com C53 e ocupado sem C53 |
| recipe e incomplete, PRG direto | 1/1 e 0/1 | Mesmo arquivo. O PP exige missing.ch só no segundo perfil. Corrigir primeiro a receita |
| variable, dynamic, operand, encoding | 1/1 cada | Resolução não lexical, macro, instrução sem modelo e bytes incompatíveis com a prévia UTF-8. Página 2 e identificador de 32 caracteres também recusados |
| trace, dois PRGs e VM ST | 2/2, 14 envios observados | Os eventos 15 e 18 têm offsets 143 e 152 e os mesmos dois candidatos físicos. Frame MIDDLE:RESULT e corpo Parent. A sequência 30 de Child contém 33 de Parent por Super |
| main, alternate e índice limpo | 1/1 por consulta válida | A receita direta inclui bridge.ch e nested.ch. O mesmo nome de regra não transporta identidade entre perfis. Uma falha 0/1 conserva consulta histórica |
| mix, app.hbp | 2/2 frias e 2/2 reutilizadas | Uma chamada física de Str em module.prg. A política só seleciona esse módulo. legacy.prg conserva o warning sobre UNUSED |
| intl, utils/hbi18n/hbi18n.hbp | 1/1 fria e 1/1 reutilizada, três CH | Len em Main nas linhas 78, 102 e 125, LoadFiles em 255 e LoadFilesAsHash em 271. Limites de posição, instrução e origem PP. O nível estrito retorna 3 mesmo preservando os cinco fatos |
| rtl11 e APPLY, cliente do SHA base | 3/3 no RTL, 2/2 por perfil completo e 1/2 no subconjunto | Alert com 11 posições e ADir com quatro. LeftSide varia entre TWICE e OTHER. RightSide permanece FIXED. O subconjunto não autoriza proposta na regra |

A árvore abaixo usa o pai observado, sem resolver automaticamente o sítio de origem. A tabela completa e os eventos estão no JSON de 76.

```text
15 MIDDLE:RESULT → Parent
18 MIDDLE:RESULT → Parent
...
30 CHILD:RESULT → Child
  33 PARENT:RESULT → Parent
```

O [guia](USAGE.md) traz pergunta, CLI copiável, cliente compilável e configuração de adesão. A [tarefa independente](DISCOVERY.md) tem preparação e conferência separadas. Os testes automatizados confirmaram os dois canais de processo. A sessão atual conhece o gabarito e não comprova descoberta independente.

## Matriz de decisão e custo

A regra experimental pede revisão de chamada física de Str em ShowCost. O build hbmk2 termina antes da etapa de política. O retorno do processo externo pode suspender a entrega, sem reescrever o produto. A referência sem HBCI levou 417,246 ms e o retorno ao fluxo original 371,643 ms. Ambos produziram o mesmo SHA-256 5364724bf4e0c6cd67080104aa76b09211bdadc509847d9b02195b794f1d419e, stdout vazio e W0003 idêntico em stderr. O teste confere os mesmos bytes em todos os níveis. Uma amostra por condição.

| Nível | Saída para uma chamada nova | Retorno e entrega | Build / etapa opcional em ms |
|---|---|---|---|
| off | Sem consulta, mesmo sem CLI instalada | 0, segue | 360,506 / 49,970 se invocar o seletor externo |
| audit | JSON com ocorrência, contexto e limites | 0, segue | 464,820 / 222,066 |
| warn | JSON e resumo em stderr | 0, segue | 421,476 / 183,269 |
| block | JSON de violação comprovada da regra escolhida | 1, suspende | 392,074 / 209,380 |

Configuração inválida retorna 2. Falha da ferramenta retorna 5. Em block, referência inválida, visão indisponível, correspondência ambígua ou lacuna com cobertura exigida retornam 3. Uma macro sem chamada física comprovada deixa violations vazio. Sem exigência de cobertura a lacuna isolada permite seguir com certificação indisponível. A política nunca atesta segurança do programa. physical_inventory_only limita a resposta à relação observada na unidade. Um erro do build original permanece erro do build. A retirada do comando opcional elimina inclusive o custo do seletor off.

O índice misto levou 150,714 ms frio e 18,633 ms em reuso. O real levou 156,936 e 17,305 ms. A edição de duas linhas em main levou 280,503 ms até a primeira resposta, incluindo update de 38,363 ms. Frio e reuso de 107,503 e 11,514 ms. A compilação com emissão levou 2,647 ms, com 4.399 bytes de transporte, decode de 0,985 ms e persistência de 8,499 ms. A emissão está incluída na coleta. Não somar tempos sobrepostos.

Seis [amostras](results/migration.json) em processos novos. Cada tripla em cost.repeats dá consulta total em ms, composição interna em ms e bytes de stdout. Totais entre 170,946 e 208,145 ms, composição de 0,7427 a 1,7434 ms, 2.073 bytes. A aproximação de inicialização por version variou de 138,047 a 201,444 ms. Estado principal de 354.979 bytes ao final, pico de filho de 28.036 KiB. Uma consulta de cada vez com regressões concorrentes e cache do SO sem limpeza. Cargas e instalações diferentes têm custos diferentes. Sem estimativa do modelo, ganho alegado ou mudança de arquitetura que exija nova matriz 8B.

## Interface, controles e reprodução

A instalação experimental mantém 0.8.0 e ABI 9. hbci.rename v1 recebeu campos aditivos rule, location, evidence, alternatives, action e boundaries quando aplicáveis. first_missing permanece legível pelos clientes anteriores. A árvore lê hbci.dispatch v1 sem mudar a relação de despacho. hbci.audit v1 devolve a unidade integral, sem paginação, com ocorrência, sítio, execução, revisão, regra e contexto. Para uma unidade grande esse formato pode consumir muita memória. O seletor admite um nome ASCII por projeto e perfil na configuração externa. Uma mudança da própria linha, inclusive comentário, pode gerar nova ocorrência. Confira os [critérios de identidade](DECISIONS.md) e os [oráculos prévios](ORACLES.md).

O primeiro acesso ao fork falhou por DNS no sandbox e funcionou com acesso autorizado. O primeiro extrator de opcodes ignorava o inicializador explícito de HB_P_AND. O teste de cardinalidade falhou e o controle foi corrigido. A receita sintética inicial usava -gtcgi, recusado pelo filtro de descritores revisados. Retiramos a opção dispensável sem mudar a aceitação de receitas. A ausência de missing.ch, E0020, baseline adulterada e ferramenta ausente são controles negativos intencionais.

Na raiz, com os pré-requisitos de [SETUP.md](SETUP.md), execute em Bash. Use um diretório de resultados novo. O agregador processa apenas fluxos de comandos concluídos com sucesso. Os tempos, UUIDs, caminhos, digests de receita, identificadores e sessões podem variar.

```bash
set -euo pipefail
lab=experiments/upstream-intelligence/76-80-diagnostics
out=$(mktemp -d /tmp/hbci-evidence.XXXXXXXX)
"$lab/reproduce.sh" all >"$out/current.json"
"$lab/reproduce.sh" historical >"$out/history.stream"
python3 -B "$lab/summarize.py" "$out/current.json" "$out/history.stream" "$out/results"
```

Também é possível executar classify, migrate ou levels isoladamente. O modo all compila o cliente atual e o fonte exato do SHA base. O modo historical chama os modos all e historical de 71–75. Nesta execução rodamos os dois comandos anteriores separadamente e repetimos os controles de 66–70, 71–75 e 41–45 na instalação final. Em paralelo usamos diretórios privados distintos. A indexação não executou a aplicação. Os controles herdados de VM executam somente fixtures revisadas com isolamento de usuário, rede, PID e montagem. Nenhuma proposta foi aplicada a programa real.

## Regressões e decisão final

A [regressão cumulativa](results/regression.json) e a instalação nova passaram. Dezoito receitas diferenciais com falhas previstas em fixture-invalida e outer-param. M19 62/62. RTL 74/74 elegíveis de 112 descobertas, 38 excluídas. Core 112/112, com 74 reutilizadas e 38 recolhidas na sequência operacional. O ensaio separado de chamadas em Core registrou 19.411,139 ms frio e 182,097 ms em reuso de 112. O perfil contrib teve 15 descritores aceitos, 58 recusados e um excluído explicitamente entre 74. O JSON conserva os motivos por caminho. O universo anterior de 301 permanece separado.

Cinco grupos PP, quatro de revisão, seis semânticos, link gc0–gc3, três envios na VM, três rotas HRB e cinco mutações de transporte recusadas. Passaram cadeias profundas e ciclos, compatibilidade, armazenamento, distribuição, recuperação e 12 consultas de adoção sem divergência. A reprodução histórica começou durante a transição. As verificações iniciais de 66–70 e parte das de 61–65 instalaram revisões intermediárias ou a referência arquivada. Repetimos 66–70 integralmente na instalação final aa824b7b3b184792289d4ded. O ensaio de efeitos, Core e os controles de adoção usaram essa instalação e suas referências próprias. O cliente anterior também foi compilado diretamente da base e validado nela e na ferramenta nova.

A conferência de espaços pelo Git aponta somente a linha em branco com espaço e o final em branco da SPEC entregue pelo operador. Esses bytes foram preservados para garantir a identidade dos blobs. Os demais arquivos passaram na verificação.

A novidade é uma explicação de limites com migração externa revisável. Manter A e os fatos nativos seletivos. O ponto de leitura de 8B serve para fatos locais. Não há evidência suficiente para investigar agora um flag nativo de política. O risco transferido é tomar a correspondência física por identidade semântica permanente ou a cobertura local por garantia de produto. Antes de ampliar, revisar a [dívida](DEBT.md) e manter separadas as decisões futuras sobre confiança, tipos explícitos e contratos opcionais. Sem inferir declarações. Encerrado em 80.

## Autoridade semântica e risco de drift

Diego restringiu as implementações independentes de regras do Harbour a **experimentos temporários de viabilidade**. A [decisão permanente](../hbci/HBCI-ARCHITECTURE.md#decisão-permanente-de-diego-ao-encerrar-o-ciclo-12) preserva os resultados obtidos. Este registro cobre dependências encontradas no recorte de 76–80 e nos controles herdados. O Ciclo 12B permanece reservado. Nenhuma substituição foi implementada neste adendo.

Os caminhos curtos abaixo partem de `hbci/hbci_runtime/`, exceto quando apontam para o laboratório ou para a raiz do Core. As fontes oficiais citadas foram comparadas com a revisão `4b1fbdf964b8520ccd3a03d710512e50df682f53`.

### Dependências temporárias diretas de 76–80

| Origem e consumidor | Conhecimento independente e risco | Autoridade e possibilidade de reutilização |
|---|---|---|
| Herdada de `rename.preview`, deslocada para `diagnostics.MACROS` e `boundaries`. Novo consumidor em `audit.collect` | A lista numérica 38–47, 123, 124, 127 e 146 decide quais instruções sinalizam macro. Uma renumeração ou operação nova pode alterar o veto de rename e a cobertura da auditoria. A classificação indica presença na unidade, sem provar o alvo ou a execução | `include/hbpcode.h` define os códigos. `src/vm/hvm.c`, em `hb_vmExecute`, define o comportamento. Preferir fato de emissão oficial ou classificação compartilhada com o Core. O teste novo em `76-80-diagnostics/classify.py` extrai a ordem do enum e compara o prefixo HB_P_MACRO. Detecta divergência nessa revisão, sem validar comportamento |
| Herdada em `rename.preview` e `transport.decode` (location e argument_location). **Duplicação nova** em `cli.run` para audit, `audit.collect` e `76-80-diagnostics/policy.py` em evaluate | ASCII, isidentifier e conversão para maiúsculas em Python restringem seletores, comparação de grafia e confirmação dos bytes. A nova política repete o filtro da CLI. Podem perder casos aceitos pelo Harbour. O teto de 31 do rename é uma escolha da interface. UTF-8 do diff e limite de página também são restrições locais | `include/hbdefs.h` e `include/hbpp.h` definem as classes de caracteres. `src/pp/ppcore.c` em `hb_pp_tokenUpper` e `src/macro/macrolex.c` tratam os respectivos contextos. `include/hbvmpub.h` fixa HB_SYMBOL_NAME_LEN em 63 nesta revisão. Consumir grafia canônica e intervalo emitidos na origem, selecionar por ID e validar propostas pelo compilador da receita |
| Herdada de `rename.preview`, agora exposta por códigos de conflito | Procurar o nome de destino em declarações, escopos, invocações e regras PP de toda a unidade é um veto conservador. Pode recusar homônimos inofensivos. Interpretá-lo como resolução de escopo ou captura reproduziria uma decisão da linguagem | `src/compiler/hbmain.c` em `hb_compVariableFind` e `hb_compSymbolFind`, PP efetivo e vínculos observados por `observer.c` em `up17_resolved` e `up18_selected`. Comparar decisões oficiais antes e após recompilação controlada, como nas fixtures de 71–75 |
| Herdada de `observer.c` em `up56_instructions`. Novo uso da marca unsupported por `diagnostics.boundaries` | O switch local interpreta operandos e agrupa instruções em operações. A auditoria usa a cobertura desse modelo. O opcode 104 sem modelo de valores não demonstra dinamismo. A etapa 76 não acrescentou comportamento de pilha ao switch | `src/compiler/hbpcode.c` em `hb_compPCodeSize` já fornece o tamanho. O significado vem de `hb_vmExecute`. Reutilizar eventos da emissão ou metadados compartilhados com a VM para operandos e capacidades. O tamanho isolado não fornece semântica |

### Dependências herdadas dos controles

| Arquivos, funções e funcionalidades | Risco e autoridade correspondente | Caminho possível |
|---|---|---|
| `value_flow.summarize`, `value_flow.value_query`, `effects.branch_paths` e `effects.local_summary` alimentam fluxo, argumentos e efeitos | O modelo local calcula consumo e produção da pilha, slots, posição dos argumentos, sucessores e retorno. A VM decide isso em `src/vm/hvm.c`, inclusive `hb_vmExecute` e `hb_vmSend`. Saltos, referências e operações desconhecidas limitam a prova | Obter do Core transferências e sucessores ou uma descrição única usada pela VM e pelo observador. Manter fora dele o ponto fixo, as consultas e a invalidação. A auditoria de chamadas físicas não depende desse interpretador |
| `60a-60e-architecture/native.c` em `function_facts`, consumida por `facts.py` em calls e reaching | O protótipo B mantém pilha e definições lineares próprias mesmo rodando no compilador. Usa o tamanho oficial, mas reproduz parte do comportamento de `hb_vmExecute`. Afeta as comparações de fluxo de 8B | Aproveitar o ponto de observação de leitura antes da otimização e na saída. Substituir futuramente a simulação por fatos oficiais. O protótipo não fundamenta o bloqueio do Ciclo 12 |
| `observer.c` em `class_operands` e `up19_message`, `project.class_rows`, candidatos de `dispatch.query` | Nomes como NEW e ADDMETHOD e posições de argumentos de ADDMULTIDATA reproduzem convenções de construção de classes. Mudanças em `include/hbclass.ch` e `src/rtl/tclass.prg` podem invalidar essas associações. A seleção efetiva cabe a `src/vm/classes.c` em `hb_objGetMethod` | Preservar expansão PP e fatos de registro e seleção quando observados. Compartilhar descrições com a implementação oficial quando disponíveis. Sem essa evidência, manter candidatos e o primeiro vínculo ausente |

### O que é análise derivada

Agrupar ocorrências que o compilador já classificou como chamada, comparar hashes de dependências, preservar candidatos, percorrer o grafo e invalidar uma exceção são análises derivadas ou decisões de política. A regra de revisão de Str ou Len pertence ao projeto. Não descreve validade do programa. A parte experimental da identidade é a hipótese de correspondência estrutural entre edições, separada do risco de normalização lexical.

Em `dispatch.paths` e `76-80-diagnostics/render.py`, associar eventos pelo pai observado e apresentar o frame e o corpo da sessão ST preserva a seleção da VM. Escolher um método pela grafia, por um único candidato ou por coincidência de linha seria uma nova regra de resolução. Os dois envios da linha 13 continuam com as alternativas intactas. Não foi introduzida gramática paralela, resolução geral de métodos nem nova simulação de pilha nas etapas 76–80.
