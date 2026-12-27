# HBCI · Plano de evolução após o Marco 20

Versão 1 · Etapas 21 a 45 · Cinco ciclos de engenharia e revisão

## Finalidade

Equipar o Codex para manter o Harbour Core e aplicações Harbour reais. A mesma ferramenta deve servir para descobrir projetos, localizar definições e usos, avaliar impacto, acompanhar uma edição e dizer com clareza o que ainda depende da execução. Cada etapa deixa uma capacidade verificável ou uma limitação demonstrada. Cada ciclo entrega uma versão utilizável e um relatório independente.

O operador autoriza um ciclo por vez em seu prompt. Leia o plano inteiro para tomar decisões compatíveis com as próximas etapas. Execute autonomamente as cinco etapas do ciclo autorizado, sem encerrar a sessão ao trocar de etapa. Após publicar o ciclo, pare para revisão. As etapas futuras são planejamento revisável. Não antecipe sua execução.

## Calendário de revisão

| Ciclo | Etapas | Resultado que Diego poderá experimentar | Branch novo | Diretório de evidências |
|---|---|---|---|---|
| 1 | 21–25 | Abrir projetos reais além de src/ e consultar suas dependências | experiment/hbci-21-25-projects | 21-25-projects |
| 2 | 26–30 | Explicar como um comando de CH se transforma em código e localizar usos | experiment/hbci-26-30-preprocessor | 26-30-preprocessor |
| 3 | 31–35 | Navegar por classes, escopos e dados em aplicações | experiment/hbci-31-35-semantics | 31-35-semantics |
| 4 | 36–40 | Atravessar fronteiras Harbour/C e reconhecer os limites da resolução dinâmica | experiment/hbci-36-40-runtime | 36-40-runtime |
| 5 | 41–45 | Instalar, manter e usar uma distribuição experimental em trabalhos reais | experiment/hbci-41-45-adoption | 41-45-adoption |

A revisão do ciclo decide o que manter, corrigir ou reordenar no seguinte. Uma correção motivada por evidência entra primeiro no ciclo seguinte e conserva o histórico. Não crie etapas adicionais silenciosamente.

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

# Ciclo 2 · Pré-processador e proveniência

Pergunta de revisão — O Codex consegue explicar de onde surgiu um identificador e quais usos de uma regra mudariam com a edição de um CH?

### 26 · Dependências contextualizadas de headers

Estenda o índice com inclusões diretas e transitivas, entradas repetidas, ordem, arquivos homônimos, ausências relevantes e perfil ativo. Aproveite os eventos reais do PP. Mostre a cadeia de inclusão mais curta e as demais sob demanda.

**Aceite.** Dois projetos reais e uma fixture com nomes iguais em diretórios distintos. Criação de CH prioritário, remoção e troca de ordem devem alterar o resultado sem contaminar outro perfil. Mostre um caso de inclusão repetida e o limite do que foi observado.

### 27 · Linha do tempo das regras

Instrumente o ciclo de vida de definições, remoções, redefinições e escopos efetivamente suportados pelo PP oficial. Selecione casos reais no inventário. Identifique por evento a regra ativa em determinada ocorrência e as transições que justificam a escolha.

**Aceite.** Mesma grafia ligada a regras diferentes em pontos diferentes, com pelo menos uma redefinição e uma remoção. Confronte com produtos oficiais PPO/PPT quando aplicável. Não associe uma regra globalmente apenas por nome.

### 28 · Comandos, traduções e identificadores compostos

Siga #command, #xcommand, #translate e #xtranslate conforme recursos encontrados. Represente gatilho, partes literais, parâmetros capturados, concatenação, expansões encadeadas e multiplicidade de resultados. Preserve a relação entre origem, entidade semântica e ponto onde uma edição teria efeito.

**Aceite.** Um comando real e um controle original que gerem chamadas sem a grafia da função no PRG. Prove origem composta de pelo menos um símbolo e trate sem ambiguidade expansão de um para muitos e de muitos para um. Não invente um intervalo físico único.

### 29 · Consultas inversas e impacto de edição de CH

Ofereça pela CLI consultas de origem e consumidores de uma regra específica. Separe arquivos que incluem o header, expansões de fato observadas e chamadas resultantes. Faça paginação estável. Mostre diferenças entre duas configurações sem executar ramos inativos como se fossem ativos.

**Aceite.** Altere uma regra em fixture consumida por três unidades, uma delas com ramo inativo. Compare relacionamentos antes e depois, conserve o snapshot anterior e explique cada invalidação. Distinga impacto possível de impacto observado.

### 30 · Validação do PP em bibliotecas independentes

Congele a implementação e confronte-a com famílias reservadas de contrib, utils e tests, incluindo hbclass.ch quando pertinente. Valide integridade de posições em arquivos com tabs, CRLF, caracteres multibyte e finais de linha distintos. Use coordenadas em bytes base 1. Teste contenção do tamanho de respostas longas.

**Aceite.** Regressão das etapas 21–29, matriz por construção e perfil, exemplos de consulta e diagnóstico de origens perdidas. Inclua reprodução que parte de um uso gerado e chega à regra real. Publique e pare antes da etapa 31.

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

# Ciclo 5 · Distribuição, desempenho e adoção

Pergunta de revisão — O HBCI pode acompanhar a manutenção de um checkout em evolução e de uma aplicação independente sem exigir que o programador conheça os experimentos?

### Base experimental herdada do ciclo 4

Os complementos aprovados das etapas 36 e 40 integram a regressão
acumulada da etapa 45. Execute
`experiments/upstream-intelligence/36-40-runtime/reproduce.sh all` para
repetir as baterias anteriores e os ensaios complementares pela CLI
instalada em área temporária. O ensaio nativo requer a toolchain local
Linux/GCC e os artefatos indicados no relatório do ciclo 4.

Preserve os seguintes resultados no recorte das receitas e fixtures:

- Descoberta de provedores nativos, reprodução exata de objetos e
  associação ao fonte com evidência de seção e linha.
- Correlação entre emissão do compilador e offset final do P-code,
  com observação do opcode e do slot de símbolo pela VM instrumentada.
- Seleção de métodos em envios calculados e correlação com a entrada no
  corpo na mesma sessão síncrona.
- Disponibilidade do símbolo público HRB antes da carga, durante a
  carga e após a descarga, valores observados entre PRGs e
  comportamento misto de codeblocks, macros e locais destacados.

Os resultados são demonstrações controladas. Permanecem limites de
pesquisa na descoberta arbitrária de provedores Harbour/C, no mapeamento
completo fonte–P-code dentro de blocos embutidos, na resolução geral de
despacho dinâmico, na instrumentação de aplicações arbitrárias e na
correlação concorrente ou multithread. Os valores da fixture sustentam
afirmações sobre a execução observada. Rastreamento interprocedural
estático completo, verificação geral de tipos explícitos e prova geral
de segurança de refatoração seguem fora da cobertura demonstrada.

Na etapa 41, considere a dependência de transporte dos eventos da VM
descrita nas [decisões do ciclo 4](experiments/upstream-intelligence/36-40-runtime/DECISIONS.md#transporte-dos-eventos-da-vm).
Mantenha a instrumentação da VM como origem dos fatos de execução.
A adoção de um protocolo novo e a eliminação dos limites de pesquisa
ficam fora dos critérios de aceite do ciclo 5.

### 41 · Compatibilidade e evolução do observador

Diferencie versão da ferramenta, ABI do transporte, revisão do compilador e revisão do projeto. Investigue pelo menos duas revisões locais disponíveis ou um delta controlado e documentado quando a segunda não estiver disponível. Demonstre como adaptar ou recusar mudanças no compilador, headers e regras Make. Não relaxe validações para aceitar uma revisão incompatível.

**Aceite.** Branch com PRG modificado, regra Make divergente e observador incompatível têm diagnósticos distintos. Demonstre upgrade de versão e retorno à anterior em prefixo privado. Um usuário de aplicação deve poder identificar exatamente qual compilador analisou seu código.

### 42 · Desempenho e armazenamento em uso prolongado

Meça os projetos dos ciclos anteriores, custo de validação Python, documentos repetidos, consultas com muitos chamadores, revalidação de dependências e indexação sem mudanças. Simule várias revisões em fixtures. Faça profiling antes de otimizar. Avalie retenção, paginação e deduplicação preservando histórico explícito e integridade.

**Aceite.** Antes/depois sobre as mesmas cargas, separando frio e quente, número de medições e p50/p95 quando úteis. Verifique paridade da projeção, pico de memória e tamanho do índice após as revisões. Teste limpeza segura em área descartável com arquivos sentinela alheios.

### 43 · Distribuição experimental independente

Prepare uma distribuição local reproduzível para a plataforma demonstrada. Teste uso sem árvore de experimentos e, quando tecnicamente e juridicamente viável, sem exigir do consumidor final os fontes completos do compilador. Inventarie componentes e licenças, sem publicar binários nem garantir permissões não verificadas. Preserve a alternativa de construção local. Separe dependências obrigatórias das opcionais.

**Aceite.** Instalação, diagnóstico, projeto externo, atualização e desinstalação em dois prefixos isolados. Demonstre proteção contra colisão com executável alheio, caminhos com espaços e dependências ausentes. Documente claramente o que ainda depende do checkout oficial. Nenhuma instalação permanente nesse ciclo.

### 44 · Experiência real do Codex

Aplique a CLI instalada a pelo menos dez perguntas inéditas de manutenção distribuídas entre Core, biblioteca, utilitário e aplicação temporária. Inclua pergunta sem alvo conhecido, dependência de CH, classe, variável, impacto, vínculo externo e uma consulta após edição. Use gabaritos definidos previamente. Registre quantidade e tamanho das respostas, número de consultas e necessidade de confirmação no fonte. Não compare modelos ou regex.

**Aceite.** Resolva as perguntas usando a interface pública, sem SQL manual nem leitura de logs internos para perguntas comuns. Corrija atritos comprovados e repita. Entregue AGENTS-HBCI.md conciso, guia de adoção por projeto e exemplos com comandos reais. Não altere as instruções instaladas do operador.

### 45 · Candidato de entrega e decisão de adoção

Faça instalação limpa a partir do pacote consolidado, execute a regressão acumulada, reabra em outra sessão de processo, atualize e teste recuperação. Use um projeto reservado de família diferente. Classifique prontidão separadamente para manutenção do Core, aplicações PRG/CH, bibliotecas e investigação dinâmica. Registre recursos experimentais desabilitados por padrão e riscos conhecidos.

**Aceite.** Entregue matriz final de compatibilidade e cobertura, documentação de instalação e reversão, manifesto de versão, resultados reproduzíveis e recomendação de adoção. Identifique o primeiro trabalho real apropriado para Diego e o que ainda não deve ser automatizado. Faça push apenas do branch autorizado. Não publique release, não instale permanentemente e não inicie novo ciclo.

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
