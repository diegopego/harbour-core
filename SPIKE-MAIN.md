# Especificação executável · HBCI 41–45

Base aprovada `2b548e74ef31b72ecf3cf9e75e2be99e4becd8d1` em
`experiment/hbci-36-40-runtime`. Publicação exclusivamente no fork
`diegopego/harbour-core` nos dois branches autorizados pelo operador.
Configuração declarada pelo operador: GPT-6.2 Sol, raciocínio Light,
velocidade Standard, sem subagentes.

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

## Requisitos complementares autorizados

Registre a direção arquitetural de Diego no HBCI e preserve a autoridade
das ferramentas oficiais. Mantenha a ativação explícita dos ensaios
dinâmicos, com fixtures verificadas e isolamento experimental
documentado. Investigue proveniência e compatibilidade dos artefatos,
transporte textual da VM e opções de consumo programático, inclusive
cliente Harbour. Entregue guia de adoção, AGENTS-HBCI.md, registro de
dívida técnica e prontidão também para manutenção assistida por IA.
Sintaxe e flags de linguagem, tipagem e contratos ficam fora do ciclo.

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
