# SPIKE 02 — Independent Harbour AST Architecture Audit

## 1. Autorização e contexto

Diego solicita uma auditoria arquitetural independente e experimental
da infraestrutura AST existente neste fork do Harbour Core.

Este trabalho faz parte de uma série de experimentos sobre inteligência
de código, engenharia de compiladores e ferramentas de desenvolvimento
assistidas por inteligência artificial.

O responsável pelo projeto é um programador sênior em Harbour,
com conhecimento profundo da linguagem e de suas aplicações práticas.
A infraestrutura AST foi desenvolvida experimentalmente, utilizando
conhecimento pragmático e investigação progressiva.

Todas as decisões arquiteturais existentes podem ser questionadas.

Nenhuma implementação experimental deve ser considerada definitiva
ou obrigatória apenas porque já recebeu investimento de desenvolvimento.

Ao mesmo tempo, preserve e valorize soluções existentes que demonstrarem
correção, eficiência e qualidade arquitetural.

Sua função neste spike é atuar como engenheiro de compiladores,
pesquisador e auditor técnico independente.

## 2. Metadados da execução

Configuração declarada pelo operador:

- Modelo: GPT-6.2 Sol
- Reasoning effort: Medium
- Speed: Standard
- Subagentes: desabilitados

Registre esses dados no relatório como informações fornecidas pelo
operador.

Caso a identidade efetiva do modelo ou outras métricas sejam
disponibilizadas pelo ambiente, registre-as separadamente.

Não deduza a identidade do modelo a partir do AGENTS.md.

Não altere o modelo, o esforço de raciocínio ou a configuração do Codex.

## 3. Precedência das instruções

Leia o AGENTS.md existente e identifique suas premissas.

Para esta investigação, Diego suspende explicitamente as restrições
arquiteturais anteriores que possam impedir uma avaliação independente.

Em particular:

- É permitido questionar a utilização do compilador Harbour como
  fonte primária de análise.
- É permitido investigar parsers independentes.
- É permitido investigar gramáticas alternativas.
- É permitido investigar arquiteturas híbridas.
- É permitido questionar o modelo atual de hooks.
- É permitido questionar decisões registradas em doc/ast.
- É permitido recomendar a substituição de componentes existentes.
- É permitido propor uma arquitetura inteiramente nova.
- Não prossiga automaticamente com as tarefas pendentes de
  doc/ast/STATUS.md.
- Não atualize doc/ast/STATUS.md ou doc/ast/identity.md neste spike.

Preserve as demais instruções aplicáveis de segurança, integridade,
Git, privacidade e conservação do trabalho existente.

O resultado desta investigação deve permanecer separado do diário
do experimento AST original.

## 4. Preparação do ambiente e organização

Verifique inicialmente:

- git status -sb
- git log -1 --oneline
- git remote -v
- branches locais e remotas relevantes

Confirme que a base de trabalho contém o experimento AST e os
resultados do Spike 01.

A branch inicial esperada é:

experiment/spike-01-code-intelligence

Crie e utilize uma branch derivada:

experiment/spike-02-ast-audit

Caso ela já exista, verifique seu estado e prossiga sem descartar
trabalho anterior.

Preserve integralmente as alterações locais do usuário.

Organize os experimentos da seguinte maneira:

SPIKES.MD
experiments/code-intelligence/spike-01/SPEC.md
experiments/code-intelligence/spike-02/SPEC.md
experiments/code-intelligence/spike-02/REPORT.md
experiments/code-intelligence/spike-02/results/

Antes de qualquer alteração, preserve o conteúdo integral do SPIKES.MD
original em spike-01/SPEC.md.

Transforme o SPIKES.MD da raiz em um índice permanente dos experimentos,
com identificação, objetivo, estado e links para especificações e
relatórios.

Registre esta especificação técnica em spike-02/SPEC.md, preservando
todos os requisitos e omitindo apenas conteúdo conversacional.

Faça um commit separado dessa organização.

Não altere os resultados já publicados do Spike 01.

## 5. Objetivo principal

Avaliar se a arquitetura experimental AST existente neste fork é uma
fundação tecnicamente adequada, sustentável e extensível para:

1. Navegação por símbolos.
2. Localização de definições.
3. Localização de referências.
4. Refatoração segura.
5. Renomeação de símbolos.
6. Análise estática.
7. Desenvolvimento de um servidor LSP.
8. Inteligência de código para agentes de IA.
9. Manutenção e evolução do próprio Harbour Core.
10. Projetos comerciais Harbour de grande porte.

Investigue também se esses objetivos deveriam compartilhar a mesma
infraestrutura ou possuir componentes especializados.

## 6. Construção de uma referência de controle

Utilize como referência original o repositório oficial:

https://github.com/harbour/core

A branch principal oficial é master.

O fork de trabalho é:

https://github.com/diegopego/harbour-core

Identifique:

- HEAD da branch experimental.
- HEAD atual do upstream master, quando acessível.
- HEAD do master do fork.
- Ancestral comum apropriado.
- Divergências entre a base histórica do experimento e o upstream.
- Alterações efetivamente introduzidas pelo experimento AST.

Não atribua ao experimento alterações realizadas independentemente
pelo upstream.

Utilize árvores isoladas para comparar:

A. Harbour original na referência histórica adequada.
B. Harbour original na versão atual, quando viável.
C. Harbour contendo a infraestrutura AST experimental.

Fixe os respectivos SHAs no relatório.

Não faça merge, rebase ou atualização das branches originais.

Não utilize reset destrutivo nem git clean.

## 7. Auditoria da implementação existente

Investigue diretamente os fontes, scripts, testes e resultados.

Consulte, entre outros:

- AGENTS.md
- doc/ast/STATUS.md
- doc/ast/roadmap.md
- seções relevantes de doc/ast/identity.md
- tests/ast/
- src/compiler/
- src/macro/
- src/pp/
- src/vm/
- include/
- experimentos adicionais relacionados
- resultados do Spike 01

Evite carregar documentos extensos integralmente quando a consulta
direcionada for suficiente.

Construa um mapa dos componentes existentes.

Para cada componente identifique:

- Responsabilidade.
- Interfaces.
- Entradas.
- Saídas.
- Dependências.
- Acoplamento.
- Invariantes.
- Estado de maturidade.
- Testes existentes.
- Limitações conhecidas.
- Limitações descobertas durante a auditoria.

Diferencie o que já pertencia ao Harbour original daquilo que foi
introduzido pelo fork experimental.

## 8. Classificação da representação atual

Determine precisamente quais representações existem no projeto.

Investigue conceitos como:

- Token stream.
- Concrete Syntax Tree (CST).
- Abstract Syntax Tree (AST).
- Lossless Syntax Tree.
- Event stream.
- Intermediate Representation (IR).
- High-level Intermediate Representation (HIR).
- Symbol table.
- Scope graph.
- Binding graph.
- Semantic model.
- Source map.
- Control Flow Graph (CFG).
- Call graph.
- Project index.

Para cada conceito, determine se a infraestrutura existente:

- Implementa integralmente.
- Implementa parcialmente.
- Simula por meio de outra representação.
- Pode produzir sob demanda.
- Ainda não oferece.
- Não necessita oferecer para seus objetivos.

Não presuma que toda ferramenta de refatoração precisa de todas
essas representações.

Explique a terminologia utilizando exemplos concretos do próprio
Harbour.

## 9. Auditoria do pipeline do compilador

Reconstrua o fluxo real do compilador Harbour.

Investigue:

- Arquivo físico original.
- Leitura e tokenização.
- Pré-processamento.
- Expansão de macros.
- Regras de tradução.
- Análise léxica.
- Análise sintática.
- Reduções do Bison.
- Construção de expressões.
- Resolução de nomes.
- Representação de escopos.
- Otimizações.
- Simplificação de expressões.
- Geração de p-code.
- Geração de C.
- Geração de HRB.
- Informações de debug.

Determine em quais momentos os dados são:

- Criados.
- Transformados.
- Resolvidos.
- Descartados.
- Combinados.
- Tornados irreversíveis.

Identifique os pontos exatos em que os hooks atuais capturam dados.

Investigue quais informações já foram perdidas nesses pontos e
quais somente estarão disponíveis posteriormente.

Produza diagramas Mermaid do pipeline real e da instrumentação
experimental.

## 10. Auditoria do pré-processador e origem física

Dê atenção especial ao pré-processador Harbour.

Investigue:

- #include
- #define
- #command
- #xcommand
- #translate
- #xtranslate
- Compilação condicional.
- Includes transitivos.
- Expansões aninhadas.
- Macros parametrizadas.
- Tokens sintéticos.
- Substituições múltiplas.
- Um token físico com vários destinos semânticos.
- Vários tokens físicos produzindo uma mesma construção.
- Arquivos CH compartilhados por vários módulos.
- Diferentes perfis interpretando o mesmo código físico.

Avalie se o modelo atual de proveniência permite reconstruir:

- A origem física.
- A cadeia de expansão.
- A regra responsável.
- O contexto de expansão.
- O destino semântico.
- A possibilidade de edição segura.
- O impacto em outros consumidores.

Investigue alternativas de representação quando houver perda de
informações.

## 11. Auditoria semântica e resolução de símbolos

Investigue o tratamento existente de:

- FUNCTION e PROCEDURE.
- STATIC FUNCTION e STATIC PROCEDURE.
- LOCAL.
- STATIC.
- PRIVATE.
- PUBLIC.
- PARAMETERS.
- FIELD.
- MEMVAR.
- ALIAS.
- Classes e métodos.
- Herança.
- Codeblocks.
- Captura de variáveis.
- Escopos aninhados.
- Símbolos homônimos.
- Resolução entre módulos.
- Macros dinâmicas.
- Chamadas indiretas.
- EVAL.
- Funções externas.
- Interfaces com C.
- HB_FUNC e suas variantes.
- Código produzido por comandos de headers.

Para cada categoria relevante, classifique:

- Resolução comprovada.
- Resolução parcial.
- Candidatos possíveis.
- Resolução dependente do perfil.
- Resolução dependente de runtime.
- Informação indisponível.

Determine se o modelo atual representa adequadamente incerteza,
ambiguidade e referências externas.

## 12. Auditoria de otimizações e perda de informação

Investigue o impacto das otimizações do compilador na qualidade
da representação utilizada para análise e refatoração.

Inclua casos como:

- IIF com condição constante.
- Expressões descartadas.
- Código inalcançável.
- Variáveis eliminadas.
- Funções presentes em expressões simplificadas.
- Codeblocks descartados.
- Constant folding.
- Short-circuit.
- Capturas eliminadas.
- Outros casos identificados no código.

Analise especificamente as descobertas existentes sobre
discardedBinding e a seção 101 do diário.

Investigue se a infraestrutura está recuperando tardiamente
informações que deveriam ter sido preservadas em outra etapa.

Avalie as consequências de separar a representação utilizada para
ferramentas de desenvolvimento da representação utilizada para
geração de código otimizado.

Não presuma antecipadamente qual solução é superior.

## 13. Código incompleto e experiência de edição

Investigue a capacidade de analisar código durante uma edição.

Exemplos:

- Função incompleta.
- IF sem ENDIF.
- Parêntese não fechado.
- Classe parcialmente escrita.
- Chamada com argumento incompleto.
- Arquivo temporariamente inválido.
- Include temporariamente ausente.
- Alteração parcial de uma macro.

Determine:

- O que ainda pode ser recuperado.
- Quanto do índice anterior pode ser reaproveitado.
- Se um erro local invalida símbolos independentes.
- Como distinguir dados atuais de dados obsoletos.
- Como realizar recuperação de erros.
- Se o compilador existente oferece suporte suficiente para IDEs.
- Se uma segunda representação sintática seria justificável.

## 14. Incrementalidade e escalabilidade

Audite os mecanismos existentes de:

- Indexação inicial.
- Atualização incremental.
- Invalidação.
- Cache.
- Dependências.
- Identidade estável de símbolos.
- Atualização de arquivos CH compartilhados.
- Alteração de flags de compilação.
- Inclusão e remoção de módulos.
- Mudança de perfil.
- Consultas simultâneas.
- Consistência após falhas.

Compare resultados incrementais com análises completas independentes.

Reutilize as suítes e projetos existentes quando apropriado.

Meça separadamente:

- Inicialização.
- Análise completa.
- Atualização de um PRG.
- Atualização de um CH compartilhado.
- Consulta.
- Localização de referências.
- Prévia de refatoração.
- Consumo de memória.
- Espaço ocupado pelo índice.

Registre mediana, tamanho da amostra e dispersão quando disponíveis.

## 15. Investigação de arquiteturas alternativas

Pesquise documentação técnica primária e implementações reais de
infraestruturas de compiladores e ferramentas de desenvolvimento.

Considere, quando pertinentes:

- LLVM e Clang.
- clangd.
- Roslyn.
- rust-analyzer e Rowan.
- TypeScript Language Service.
- Tree-sitter.
- Eclipse JDT.
- GNU Bison.
- Sourcegraph SCIP.
- Projetos de análise específicos de Harbour e xBase.

Investigue especialmente:

- Árvores sintáticas sem perda de informação.
- Representação de código incompleto.
- Separação entre sintaxe e semântica.
- Análise semântica sob demanda.
- Índices incrementais.
- Identidade estável de símbolos.
- Recuperação de erros.
- Mapeamento de macros e origens.
- Separação entre compilação e ferramentas editoriais.

Forneça links para as fontes técnicas utilizadas.

Evite recomendar tecnologias apenas por popularidade.

Considere as características específicas do Harbour e o custo
real de manutenção por uma equipe pequena.

## 16. Comparação arquitetural obrigatória

Compare pelo menos cinco arquiteturas.

### A — Instrumentação atual do compilador

Manutenção e evolução da estratégia experimental já existente.

### B — Frontend nativo ampliado

Evolução do próprio frontend Harbour para expor informações
estruturais antes das transformações destrutivas.

### C — Parser independente

Parser próprio ou baseado em alguma infraestrutura existente,
com representação orientada a ferramentas editoriais.

### D — Arquitetura híbrida

Representação sintática complementar combinada com informações
semânticas produzidas pelo compilador Harbour.

### E — Arquitetura proposta pelo auditor

Apresente a melhor solução que você conceber, mesmo que seja uma
combinação ou simplificação das anteriores.

Utilize critérios consistentes:

- Fidelidade à linguagem Harbour.
- Fidelidade ao pré-processador.
- Preservação do código original.
- Qualidade da resolução semântica.
- Capacidade de refatoração.
- Código incompleto.
- Incrementalidade.
- Desempenho.
- Compatibilidade com upstream.
- Dependência do Bison.
- Complexidade de implementação.
- Complexidade de manutenção.
- Portabilidade.
- Extensibilidade.
- Utilidade para IDEs.
- Utilidade para agentes de IA.
- Viabilidade para uma equipe pequena.

Diferencie resultados medidos de avaliações qualitativas.

Evite pontuações numéricas arbitrárias.

## 17. Experimentos discriminantes

Execute experimentos que permitam distinguir as arquiteturas e
identificar problemas concretos na implementação atual.

Antes de cada experimento registre:

- Hipótese.
- Resultado esperado.
- Critério de sucesso.
- Critério de refutação.
- Evidência necessária.

Priorize casos mínimos reproduzíveis que exponham diferenças entre:

- Representação sintática e semântica.
- Código presente e código eliminado.
- Código físico e código expandido.
- Código compilável e código em edição.
- Índice incremental e análise completa.
- Símbolos locais e símbolos entre módulos.

Inclua pelo menos:

1. Uma chamada de função eliminada por otimização.
2. Uma variável capturada por codeblock.
3. Um CH compartilhado com destinos semânticos diferentes.
4. Uma regra de pré-processamento com expansão múltipla.
5. Código sintaticamente incompleto.
6. Alteração incremental de um include transitivo.
7. Símbolos homônimos em módulos distintos.
8. Uma referência dinâmica cuja resolução estática seja incerta.
9. Uma renomeação que continua compilando e altera comportamento.
10. Um caso novo escolhido pelo auditor com potencial de refutar
    uma premissa arquitetural importante.

Reaproveite casos existentes como controles.

Crie pelo menos três casos inéditos.

Quando uma alternativa arquitetural depender de uma hipótese
verificável com um protótipo pequeno, implemente a prova de conceito
em ambiente isolado.

Não implemente um compilador ou parser completo neste spike.

Não trate uma arquitetura proposta como experimentalmente validada
se houver somente uma análise documental.

## 18. Inteligência de código para o Codex

Com base nos resultados anteriores e no Spike 01, avalie quais
capacidades poderiam ser expostas ao Codex.

Exemplos:

- find_definition
- find_references
- find_callers
- find_callees
- resolve_symbol
- resolve_hb_func
- resolve_command
- trace_macro_expansion
- resolve_rdd_method
- resolve_opcode
- explain_binding
- analyze_impact
- find_related_tests
- get_source_origin

Para cada operação relevante, indique:

- Fonte de informação.
- Dados necessários.
- Precisão possível.
- Limites.
- Possibilidade de implementação incremental.
- Custo estimado de implementação.
- Necessidade de integração com clangd.
- Necessidade de execução do Harbour.

Avalie uma interface CLI local como primeira alternativa.

Considere MCP como uma opção posterior de transporte.

Não implemente um servidor MCP completo neste spike.

## 19. Revisão crítica da implementação existente

Produza uma classificação por componente.

- Manter.
- Manter com pequenas correções.
- Evoluir significativamente.
- Redesenhar.
- Substituir.
- Descontinuar.
- Investigar antes de decidir.

Para cada recomendação informe:

- Evidência concreta.
- Problema observado.
- Consequência prática.
- Alternativa.
- Custo e risco da mudança.
- Possibilidade de migração gradual.
- Condições que fariam a recomendação mudar.

Identifique também as melhores decisões arquiteturais já tomadas
no experimento.

Apresente os argumentos mais fortes contra sua própria recomendação.

## 20. Arquitetura ideal partindo do zero

Responda à seguinte pergunta de forma independente:

Se você recebesse hoje o código oficial do Harbour Core, sem nenhuma
implementação AST experimental, e tivesse como objetivo construir
uma infraestrutura moderna de análise, refatoração, navegação e
inteligência de código para agentes de IA, qual arquitetura escolheria?

Depois compare essa arquitetura com o trabalho existente.

Identifique:

- Componentes reaproveitáveis.
- Componentes ausentes.
- Componentes potencialmente desnecessários.
- Obstáculos fundamentais.
- Dívidas técnicas.
- Pontos de extensão.
- Estratégia de migração.
- Ordem recomendada de implementação.

Considere explicitamente se as alterações poderiam ser mantidas
externamente ao core oficial ou se exigiriam modificações no
compilador.

Não introduza dependências ou complexidade sem benefício justificável.

## 21. Entregáveis

Produza em português do Brasil:

experiments/code-intelligence/spike-02/REPORT.md

O relatório deve ser tecnicamente profundo e autossuficiente.

Organize-o nas seguintes seções:

1. Resumo executivo.
2. Ambiente e metodologia.
3. Revisões Git examinadas.
4. Diferenças entre upstream e fork.
5. Inventário da infraestrutura experimental.
6. Classificação das representações existentes.
7. Pipeline real do compilador.
8. Pré-processamento e proveniência.
9. Resolução semântica.
10. Otimizações e perda de informação.
11. Código incompleto e recuperação.
12. Incrementalidade e desempenho.
13. Experimentos e resultados.
14. Literatura e arquiteturas de referência.
15. Comparação das alternativas.
16. Auditoria por componente.
17. Arquitetura recomendada.
18. Estratégia de migração.
19. Aplicação à inteligência de código do Codex.
20. Riscos e pontos em aberto.
21. Crítica à própria recomendação.
22. Custos e eficiência econômica.
23. Recomendação para o Spike 03.
24. Handoff para revisão independente pelo GPT-6.3 Astra.

Inclua diagramas Mermaid quando ajudarem a compreender a arquitetura.

Inclua referências aos arquivos e linhas do código analisado.

Preserve scripts, casos mínimos, resultados estruturados e comandos
necessários para reprodução.

Os resultados devem distinguir:

- Fatos verificados diretamente.
- Resultados reproduzidos.
- Resultados históricos consultados.
- Inferências.
- Hipóteses.
- Recomendações.
- Questões em aberto.

Não invente métricas ou atribua precisão a dados indisponíveis.

## 22. Eficiência econômica

Utilize o contexto de maneira econômica.

- Processe grandes volumes de dados por meio de scripts.
- Consulte documentação e código de forma direcionada.
- Evite repetir experimentos sem hipótese nova.
- Evite carregar arquivos extensos desnecessariamente.
- Reaproveite evidências do Spike 01 quando aplicáveis.
- Salve resultados intermediários para evitar perda de trabalho.
- Não utilize subagentes.

Registre, quando disponíveis:

- Tempo total.
- Tokens consumidos.
- Créditos consumidos.
- Volume de evidências recuperadas.
- Ferramentas utilizadas.
- Dificuldades que justificariam maior esforço de raciocínio.

Se houver compactação de contexto, utilize os resultados intermediários
e a especificação versionada para continuar a investigação.

## 23. Limites de autorização

Estão autorizados:

- Criação da branch acordada.
- Organização dos arquivos de spikes.
- Criação da especificação.
- Pesquisa técnica em fontes públicas.
- Builds locais isolados.
- Criação de scripts experimentais.
- Criação de casos mínimos.
- Alterações experimentais em cópias isoladas do código.
- Produção de relatórios.
- Commits locais dos artefatos do Spike 02.

Não estão autorizados neste spike:

- Alterações permanentes no compilador Harbour.
- Alterações permanentes na implementação AST existente.
- Alterações em AGENTS.md.
- Alterações no diário original do experimento AST.
- Reescrita do histórico Git.
- Exclusão de trabalho existente.
- Push.
- Pull request.
- Publicação externa.
- Instalações globais permanentes.
- Uso de serviços pagos externos.

Não gere ZIP. Os artefatos serão revisados pelo GitHub após
publicação posterior autorizada por Diego.

## 24. Critério de conclusão

Este spike é uma investigação experimental de arquitetura.

Não encerre a tarefa após apresentar um plano.

Execute as investigações, construa as provas de conceito viáveis,
avalie criticamente as decisões existentes e produza os entregáveis.

Prossiga autonomamente nas etapas independentes quando encontrar
algum bloqueio.

Ao terminar:

- Verifique a integridade dos fontes originais.
- Confira os arquivos alterados.
- Confira os links e resultados do relatório.
- Atualize o índice SPIKES.MD.
- Faça commits locais pequenos e coerentes dos artefatos autorizados.
- Informe os respectivos SHAs.

Apresente no chat:

1. Sua conclusão arquitetural principal.
2. As cinco descobertas mais importantes.
3. As decisões existentes que você manteria.
4. As decisões existentes que você redesenharia.
5. Os problemas que considera fundamentais.
6. A arquitetura que escolheria partindo do zero.
7. Sua recomendação para o próximo spike.
8. As questões que merecem revisão independente pelo Astra.
9. Os caminhos dos entregáveis.
10. O estado final do Git.

A qualidade da investigação e a capacidade de refutar hipóteses
são os principais critérios de sucesso.

Pode iniciar.