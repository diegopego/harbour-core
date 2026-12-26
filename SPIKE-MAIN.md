# Especificação executável · HBCI 21–25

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

# Ciclo 1 · Projetos reais além do Core

Pergunta de revisão — Um programador pode apontar o HBCI para uma biblioteca ou utilitário Harbour e receber respostas úteis sem preparar à mão uma lista extensa de PRGs?

### 21 · Consolidar a ferramenta e inventariar o repositório

Estabeleça a árvore permanente, instale-a em prefixo privado e valide o comportamento herdado. Gere inventário reproduzível do checkout por famílias, incluindo src, include, contrib, utils, tests e outros diretórios relevantes encontrados. Considere extensões sem distinção de caixa, .prg, .ch, .hbp, .hbc, .hbm, .c e .h. Exclua experimentos, gerados e dependências vendorizadas das métricas principais com razões explícitas. Separe testes e exemplos aninhados em contrib das unidades de biblioteca.

**Aceite.** Reproduza o perfil Make Core do 20 e explique diferenças frente aos 112 PRGs publicados. Compare fatos canônicos e consultas conhecidas. Gere inventário por família sem dupla contagem, registre ferramentas ausentes e fixe os conjuntos de desenvolvimento e reserva. Entregue comando único de diagnóstico e inventário reproduzível.

### 22 · Descobrir projetos e capturar receitas hbmk2

Investigue o que o hbmk2 instalado consegue expor sobre .hbp, .hbc, .hbm, configuração, diretórios, flags, defines, includes, dependências e condições de plataforma. Distinga planejamento, invocação capturada, replay verificado e configuração direta. Mantenha descoberta passiva como padrão. Permita captura explícita de receitas revisadas. Registre identidade e conteúdo dos arquivos de configuração que afetam a receita. Se hbmk2 estiver ausente, investigue construção local com insumos oficiais disponíveis. Documente o limite e preserve os perfis diretos se necessário.

**Aceite.** Em dois projetos reais com estruturas diferentes, mostre origem das opções e explique discrepâncias entre receita planejada e observada. Em fixture, modifique uma dependência .hbc ou opção de perfil e demonstre invalidação. Um projeto com ação externa não autorizada deve ser recusado ou permanecer em descoberta passiva. Não escrever um interpretador paralelo dos arquivos de projeto.

### 23 · Indexar bibliotecas e consumidores em perfis separados

Use contrib/hbnf/hbnf.hbp, contrib/hbtip/hbtip.hbp e contrib/hbhttpd/hbhttpd.hbp como sementes. Verifique a condição Linux em hbtip.hbc e a dependência hbssl.hbc de hbhttpd. Escolha pelo menos uma biblioteca adicional pelo inventário. Amplie a coleta para todos os projetos elegíveis com receita verificável, registrando falhas em lote sem interromper os demais. Evite misturar testes com a biblioteca. Permita indexar um projeto por caminho e consultar seu catálogo pela CLI instalada.

**Aceite.** Demonstre duas bibliotecas reais com consultas positivas e um caso de dependência opcional ausente ou incompatível com diagnóstico. Isole símbolos homônimos de projetos não relacionados. Mostre uma relação consumidor–biblioteca com nível de prova explícito. Alteração no consumidor não deve invalidar gratuitamente outra biblioteca. Mantenha a lista de recusas e de exclusões.

### 24 · Utilitários, testes e casos reservados

Trate utils/hbtest/hbtest.hbp, utils/hbmk2/hbmk2.prg e tests/cls.prg como candidatos reais. Inclua outros utilitários, testes de linguagem e exemplos em contrib. Localize casos negativos e dependências condicionais. Analise com o compilador sem rodar os programas. Classifique falhas de ambiente, receita, fonte, ausência de suporte ou observador. Use uma biblioteca e um conjunto de testes ainda não empregados como reserva. Se um exemplo real exigir ambiente indisponível, preserve o diagnóstico e selecione alternativa adicional.

**Aceite.** Valide pela CLI pelo menos um utilitário real, um grupo de testes e um caso reservado de contrib. Demonstre localização e inversa de símbolos, isolamento entre programas com Main homônimos e consultas sobre um CH compartilhado. Relate o resultado bruto da primeira tentativa reservada. Uma unidade recusada não pode induzir resposta de cobertura completa.

### 25 · Abrir um projeto externo de ponta a ponta

Empacote o fluxo de descoberta, seleção, indexação, atualização e consulta em comandos estáveis. Monte em /tmp uma pequena aplicação original com dois módulos, dois perfis, um CH próprio e uma dependência real elegível do repositório. Instale em prefixo independente. Faça alterações controladas no PRG, CH e configuração. Valide exclusão e renomeação de arquivo, perfil ambíguo e atualização sem alteração. Inclua uma unidade sem receita confiável.

**Aceite.** Entregue um roteiro de cinco minutos com comandos copiáveis e sem edição de JSON interno. Execute as consultas em processos distintos, preserve o histórico e confirme que somente dependentes são invalidados, ou justifique invalidação mais ampla. Publique tabela por família, erros por causa e regressões. Demonstre o que um programador de aplicação já consegue fazer. Feche e publique o ciclo 1. Pare antes da etapa 26.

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
