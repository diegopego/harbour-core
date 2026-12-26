# Especificação executável · HBCI 36–40

Base aprovada `ae3f422865caacd0eee391019edf44e1e9adf9c5` em `experiment/hbci-31-35-semantics`. Publicação exclusiva em `diegopego/harbour-core`, branch `experiment/hbci-36-40-runtime`.

## Base e organização permanente

A ponta aprovada do Marco 20 é a392eeaca4aaf1228b682b391ded2b0fb2faf730 em experiment/upstream-20-operational-tooling do fork diegopego/harbour-core. A implementação validada está em fded0d4d5fd8fdeca4c49e8e1ef05687700a203e. O observador parte de harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53. Não confunda a revisão do observador com a revisão do projeto analisado.

1. No ciclo 1 leia o material de experiments/upstream-intelligence/20-operational-tooling/ e faça uma regressão antes de evoluir. Nos demais, comece pela ponta remota aprovada do ciclo anterior, indicada pelo operador. Confira SHA, ancestralidade, instruções aplicáveis, remotos, push URLs, status, índice e ignorados. Não pressuponha que a instalação persistente foi feita.
2. Diego coloca PLANO-HBCI.md na raiz uma única vez. Versione esse arquivo no ciclo 1. Conserve o plano entre ciclos. Atualize SPIKE-MAIN.md na raiz para a especificação executável do ciclo corrente, com os cinco IDs, critérios e limites completos. Confira igualdade byte a byte com SPEC.md do ciclo. Não altere AGENTS.md. Registre a configuração declarada do modelo separadamente dos dados medidos.
3. Estabeleça uma única árvore evolutiva em experiments/upstream-intelligence/hbci/. No ciclo 1 promova para ela os componentes necessários do 20, preservando atribuição e licenças. Use um commit de base identificável. Reaproveite testes históricos por referência quando possível. Não duplique o runtime por ciclo, não importe resultados de testes como fatos do índice e não exija uma cadeia de patches históricos para instalar. Mantenha intactas as pastas dos marcos 01–20.
4. Cada pasta de evidências da tabela fica em experiments/upstream-intelligence/. Nela mantenha SPEC.md, PROGRESS.md, DECISIONS.md, REPORT.md, resultados estruturados compactos e comandos de reprodução. O código, testes permanentes, instalador, contratos, exemplos e documentação de uso evoluem na árvore hbci/. Mudanças versionadas limitam-se a essa árvore, à pasta do ciclo, a SPIKE-MAIN.md e ao plano autorizado. Não altere fontes oficiais, headers, projetos de amostra originais ou relatórios anteriores.
5. Trabalhe no checkout atual. Sem clone, worktree, git archive, cópia integral, laboratório oculto, reset destrutivo, clean, stash automático, rebase ou force. Use fontes por referência. Materialize somente arquivos individuais indispensáveis à instrumentação e aos testes de edição. Instalação, builds, caches, índices e saídas de teste em áreas privadas de mktemp -d sob /tmp com limpeza segura em saída, erro e sinais. Preserve eventual instalação e dados reais do usuário. Não mude PATH permanente, perfis de shell ou configurações do Codex. Não instale pacotes globalmente.
6. Faça commits lógicos independentes por etapa, com o ID e o resultado. Use staging explícito e commits limitados aos caminhos próprios. Preserve staging alheio. Não faça cinco pushes. Ao concluir o ciclo, confira diff total contra a base, git diff --check, identidade das duas especificações, inventário e ausência de artefatos. Com autorização no prompt, publique apenas o branch da tabela no fork por push normal explícito, sem tags. Confirme o SHA remoto. Nunca publique em harbour/core ou altere branches anteriores.

## Como trabalhar sem intermediação

- Antes de cada etapa escreva em PROGRESS.md a pergunta, dependências, controles e critério de conclusão. Execute a implementação e os testes. Registre resultado, comandos reproduzíveis, erros, decisão e próxima ação. Preserve o resultado inicial dos casos reservados. Atualize a referência ao commit anterior no próximo registro. Não tente incluir o hash futuro do próprio commit no seu conteúdo.
- Ao retomar após compactação, leia este arquivo, SPIKE-MAIN.md, PROGRESS.md, DECISIONS.md, git status e git log. Confira o estado dos testes e prossiga do primeiro item pendente. Se a sessão for encerrada externamente, o histórico deve possibilitar retomada sem reconstruir a investigação. Não coloque a única cópia do progresso em /tmp.
- Para cada etapa use demonstrada, parcial, bloqueada ou falhou. Diferencie omissão segura de falso vínculo. Corrija erros dentro do escopo e repita. Um falso vínculo confirmado, uma resposta antiga apresentada como atual ou uma regressão não explicada impede aprovação integral. Preserve o último comportamento correto ou desative o caminho defeituoso com diagnóstico. Continue frentes independentes. Não marque uma etapa bloqueada como concluída para alcançar cinco.
- Não solicite decisões rotineiras. Se houver impedimento material de autorização ou conflito que ameace trabalho alheio, preserve o estado e avance no que for independente. Não espere pelo operador entre etapas. Só encerre o ciclo quando as cinco tiverem resultado documentado e não restar ação autorizada útil. Se não puder concluir, indique exatamente o bloqueio.
- O compilador oficial decide léxico, PP, gramática, reduções, escopos e vínculos. Toolchains oficiais decidem C, seleção e link. Use metadados, eventos e produtos oficiais. Não ressuscite a AST exploratória. Não duplique em Python ou outra linguagem o Harbour, o hbmk2, o Make, o linker ou a VM. Python pode orquestrar, validar, armazenar e consultar. Busca textual serve para descoberta, conferência e documentação. Não conclua vínculo por grafia.
- Inspecione receitas antes de usá-las. Perfis de terceiros podem conter comandos, plugins e ações pós-build. Não execute projetos, testes de aplicação, programas reais, hooks ou plugins desconhecidos. A indexação padrão não deve executar código do projeto. Use ferramentas e receitas locais revisadas com saídas controladas. Não baixe dependências para esconder ausências. Nos ensaios dinâmicos do ciclo 4, execute apenas fixtures mínimas próprias, revisadas e isoladas, se autorizadas no prompt do ciclo. Sem rede, serviços, dados reais ou acesso a credenciais.
- Mantenha um único produto instalável, compatibilidade declarada, erros acionáveis e comandos copiáveis. Uma capacidade nova deve chegar à CLI instalada com documentação e teste. Não deixe descobertas apenas em scripts de laboratório. Não inicie MCP, embeddings, extensão de editor, renomeação automática ou piloto comparativo de modelos. Não delegue a subagentes.

## Evidência comum aos cinco ciclos

Registre separadamente arquivos descobertos, elegíveis, selecionados, tentados, aceitos, recusados, excluídos e reutilizados. Um CH é uma dependência interpretada em contexto. Contabilize CH físicos e participações em unidades/perfis separadamente. Um teste negativo pode ser corretamente recusado. Sucesso da coleta não mede cobertura semântica.

Antes de ajustar o mecanismo, fixe exemplos com expectativas independentes, coordenadas, receita e justificativa. Reserve casos de famílias distintas para depois. Em cada ciclo proteja o recorte anterior, incluindo homônimos, capturas, perfil, histórico, mudança de CH, paridade de emissão, interrupção, isolamento e instalação externa. Execute testes focados em cada etapa e a bateria integrada no fechamento. Compare resultados canônicos em duas áreas limpas nos casos centrais. Meça tempo, tamanho das respostas e armazenamento quando pertinentes. Informe tamanho da amostra, cache e componentes incluídos. Não compare tempos de cargas diferentes como ganho.

Use os gabaritos para medir separadamente vínculos corretos, falsos positivos, omissões, abstenções, duplicações e erros de papel. Para cada evolução relevante mostre pelo menos uma resposta correta e um limite real da CLI. Se não houver evidência para uma conclusão, devolva motivo e próximo comando seguro. Uma lista vazia não comprova ausência global. Nenhuma etapa promete refatoração automática segura.

# Ciclo 4 · Fronteiras entre linguagens e execução

Pergunta de revisão — Até onde a evidência acompanha uma chamada desde o PRG e em que ponto a execução passa a determinar o resultado?

### 36 · Descoberta de provedores Harbour/C

Use os perfis capturados para identificar unidades C, C emitido, regiões embutidas, objetos e provedores candidatos relevantes. Reduza a necessidade de indicar manualmente cada C a observe-link. Aproveite o mecanismo do 20. Preserve a origem da receita e não atribua prova de seleção a uma lista de candidatos. Compare gc0 e gc3 e inclua gc1/gc2 em controles de emissão.

**Aceite.** Reproduza Alert e encontre um provedor adicional reservado. Demonstre uma definição embutida em PRG e diferencie a região C do PRG hospedeiro. Documente condições nas quais ainda é preciso fornecer uma receita ou arquivo explicitamente.

### 37 · Prova do build e invalidação das relações externas

Siga seleção de objetos e bibliotecas por evidência real da toolchain. Verifique objetos compartilhados, ordem de bibliotecas, headers C, opções e entradas de link. Mantenha o contexto de link experimental separado do contexto do usuário. Ofereça explicação de cada elo observado e do primeiro elo desconhecido.

**Aceite.** Mesmo objeto com dois provedores, um contexto alterado, um histórico e um sem seleção. Exercite header C prioritário novo. Confirme que consultas locais válidas sobrevivem à invalidação posterior. Não deduza despacho de VM do mapa do linker.

### 38 · Compilador de macros e blocos

Investigue as rotas do compilador de macros em src/macro e src/vm. Identifique lexer, gramática, código compartilhado e seleção efetiva na configuração estudada. Separe bloco comum, bloco criado pelo macrocompilador e outras construções que envolvam macros. Teste explicitamente, sem assumir a conclusão, a hipótese de detached locals em caminhos distintos.

**Aceite.** Compare casos mínimos com texto constante e dependente de dados. Registre descritores, vínculos e efeitos observados por rota, ou delimite por que permanecem desconhecidos. Não generalize a partir de um único construtor. Uma consulta de indexação estática não pode compilar e executar texto arbitrário encontrado no projeto.

### 39 · Compilação de programas em execução e VM

Investigue separadamente compilação de texto de programa, geração e carga de HRB, execução de bloco e avaliação de macro. Defina identidade de fonte virtual e vínculo entre produtor, revisão, contexto de carga e evento observado. Comece por eventos oficiais disponíveis. Instrumente o mínimo necessário apenas se existir uma pergunta concreta sem resposta. Sem execução automática na indexação.

**Aceite.** Em fixtures próprias autorizadas, separe criação, compilação, carga e execução. Demonstre que um evento observado em uma execução não se torna verdade universal. Se executar não for autorizado ou viável, entregue a parte estática e registre os elos pendentes. Compare com uma consulta normal sem runtime.

### 40 · Consulta de percurso e limites da prova

Integre os resultados em consulta compacta por posição ou identidade, com nível de evidência por elo, caminhos alternativos e motivo de parada. Diferencie fonte, PP, declaração, emissão, objeto, link, carga e execução. Evite misturar builds, sessões ou perfis. Preserve uso da CLI sem dependências nativas opcionais.

**Aceite.** Um percurso PRG→C, um PRG→PRG, um envio dinâmico e um caso de fonte virtual. Exercite configuração incompleta e invalidação de uma etapa intermediária. Registre custo adicional e limites. Publique e pare antes da etapa 41.

## Controles da revisão

Preservar as fases fonte físico, PP, expressão, resolução, P-code, geração de C, compilação C, relocações, link, carga, registro e execução. Identificar revisão, receita, build, sessão, fixture e entradas. Localizar o primeiro elo desconhecido e qualificar conflitos, fatos oficiais, inferências e premissas.

Reaproveitar Marcos 15, 19 e 20. Conferir gc0 a gc3, C embutido e reserva. Preservar candidatos, seleção e destino observado. Examinar limites de caminhos e detalhe de classes, candidatas entre unidades e despacho oficial.

Examinar blocos comuns, estendidos, aninhados, retornados, capturas de local e parâmetro, macrocompilação e texto de bloco. Distinguir diagnósticos de compilação de efeitos de execução. Conferir HB_COMPILEBUF, HB_COMPILEFROMBUF e ciclo de vida HRB com fontes virtuais constantes e dados sintéticos. Comparar a cadeia Main/MyFunc/MyFunc1 entre PRGs com o controle 22, sem antecipar análise de fluxo.

Executar exclusivamente fixtures originais revisadas, em área privada, com limites e autorização explícita. Sem dados reais, credenciais ou rede durante experimentos. A indexação permanece estática. Estudos de edição devem partir de posições justificadas do índice e validar fixture com gabarito independente.

Preservar as 18 receitas cumulativas, Core 112, universo contrib 301, PP, classes, variáveis, campos, atualização, perfis, SQLite, link e produtos. Medir estática e dinâmica separadamente. Registrar configuração declarada, verificável e medições disponíveis. Documentar analisabilidade gradual e fronteiras confiáveis, efeitos não locais, lacunas de instrumentação e prioridades futuras sem introduzir novos sistemas de análise ou sintaxe.
## Formato do relatório a cada cinco etapas

1. Decisão técnica em uma página, incluindo o que Diego consegue fazer agora.
2. Tabela de cinco linhas com pergunta, estado, implementação, gabarito, evidência e limitação. Para itens parciais, identifique causa e ação futura.
3. Comparação com a base aprovada e separação entre fatos observados, inferências e hipóteses.
4. Matriz por projeto e perfil, denominadores e resultados dos casos reservados, inclusive falhas da primeira tentativa.
5. Comandos copiáveis da CLI instalada, respostas compactas, limites e reprodutor. Inclua testes e regressões, paridade, integridade, desempenho e preservação do ambiente.
6. Lista dos commits e links permanentes para implementação, testes, relatório e resultados. Confirme o SHA final remoto na resposta da sessão.
7. Sugestões justificadas para o ciclo seguinte. Não execute o ciclo seguinte antes da revisão.

## Retomada em outra sessão do Codex

Se a plataforma encerrar uma sessão no meio de um ciclo já autorizado, retome no branch correspondente. Leia PLANO-HBCI.md, SPIKE-MAIN.md, estado Git e registros do ciclo. Confirme base e mudanças locais. Recrie apenas os artefatos descartáveis necessários. Continue as etapas pendentes sem refazer as aprovadas, sem perder alterações e sem ampliar autorizações. Se o push já ocorreu, confira o SHA e relate o estado.
