# Especificação executável · HBCI 31–35

Base aprovada `17c01c3fd8d48580b06b60c7ec2acbdff333a677` em
`experiment/hbci-26-30-preprocessor`. Publicação autorizada apenas para
`experiment/hbci-31-35-semantics` em `diegopego/harbour-core`.
Evidências em `experiments/upstream-intelligence/31-35-semantics/`.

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

# Ciclo 3 · Semântica de aplicações Harbour

Pergunta de revisão — Quais vínculos de classes, variáveis e dados o compilador consegue provar? Em quais pontos o Codex deve investigar a execução?

### 31 · Catálogo de classes e membros

Integre origem do PP, construção de classe, declaração, implementação, visibilidade e código de instalação observado. Mantenha identidades diferentes para o seletor e a rotina gerada. Diferencie classe declarada, referência ao construtor e evidência de execução. Cubra ao menos duas famílias de código além das fixtures.

**Aceite.** Navegue em ambos os sentidos entre declaração e implementação de um método em tgetlist.prg e em outra classe independente. Distinga mensagens homônimas de classes distintas. Registre o que só é candidato.

### 32 · Herança, mensagens e candidatos

Investigue a evidência nativa disponível sobre classes base, métodos herdados, sobreposições, acessores e receptores. Modele relacionamentos observáveis, preserve incerteza e associe justificativa a cada candidato. Não implemente uma segunda regra de despacho.

**Aceite.** Controle com método herdado, sobrescrito e duas classes com o mesmo seletor. Compare receptor de origem demonstrável com receptor desconhecido. Uma mensagem dinâmica não pode virar destino definitivo por haver uma única candidata no índice.

### 33 · Escopos dinâmicos e acesso a variáveis

Mapeie decisões oficiais sobre MEMVAR, PRIVATE, PUBLIC, PARAMETERS e identificadores ambíguos. Distinga declaração, qualificação explícita, resolução de compilação e valor determinado em execução. Inclua endereçamento, passagem de referência e colisão com LOCAL ou STATIC quando aceitos.

**Aceite.** Gabaritos independentes em testes do repositório e fixtures próprias com mesma grafia em diferentes escopos. Demonstre uma decisão estática e uma abstenção por dependência dinâmica. Preserve a regressão de parâmetros formais, capturas e homônimos.

### 34 · Campos, aliases e áreas de trabalho

Investigue FIELD, acessos qualificados, aliases expressos por nomes ou expressões e operações de banco expandidas pelo PP. Relacione ocorrências a operações demonstradas no compilador. Separe dependência de nome de campo, alias e área efetivamente selecionada. Não abra bases do operador.

**Aceite.** Mesmo campo em dois aliases, um acesso dinâmico e um comando expandido em projeto real. Consulte por campo e por alias sem afirmar qual DBF ou registro está ativo sem prova. Dê coordenadas e evidências disponíveis.

### 35 · Estudos completos de manutenção

Selecione pelo menos três problemas de manutenção em projetos distintos entre Core, biblioteca, utilitário e testes. Inclua uma mudança de método, uma de variável e uma de campo ou comando. Gere relatório pré-edição, execute uma edição equivalente em fixture temporária, reindexe e compare. Não aplique refatoração aos originais.

**Aceite.** Demonstre pela CLI instalada quais referências foram confirmadas, quais são candidatas e quais decisões ainda exigem revisão humana. Reserve um caso novo após congelar o mecanismo. Registre custos e omissões. Publique e pare antes da etapa 36.

## Ajustes da revisão Astra

- Reproduzir separadamente a bateria histórica de 18 receitas e adaptar seus controles ao observador corrente. Identificar e registrar hashes dos componentes e preservar todos os controles do Ciclo 2.
- Reaproveitar proveniência do PP em classes, herança e membros. Investigar clsicast, clsdata, clsscope, tgetlist, hbclass.ch, contrib e casos independentes. Tratar instalação, receptores, SELF, SUPER, acessores e caminhos de herança como evidência com limites explícitos.
- Separar ocorrência física, multiplicidade de expansões, origens compostas, operação sem intervalo editável e decisão sem posição. Usar DOUBLE e CLASS como controles.
- Usar a matriz de escopos de HBCI-CONSOLIDACAO.md. Incluir parâmetros, codeblocks, capturas, argumentos omitidos, referência e variádicos como controles de fronteira.
- Observar FIELD, aliases, áreas e MEMVAR via decisões oficiais do compilador, incluindo acesso calculado e comandos do PP. Trabalhar sem bases reais.
- Preservar evidência útil para futuras análises de fluxo, efeitos, tipos e contratos dentro do escopo atual.
- Isolar três estudos reais de edição e verificar separadamente vínculo, compilação e comportamento.
- Medir eventos, coleta, ingestão, consultas e banco em recorte comparável. Preservar admissibilidade e controles de hbmk2 e conferir referência de 226 PRGs em 301.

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
