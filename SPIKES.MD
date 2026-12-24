# SPIKE 01 — Harbour Core Code Intelligence
## Diagnóstico, experimentação e avaliação de inteligência de código para agentes de IA

Você está trabalhando diretamente no código-fonte do Harbour Core.

Este é o primeiro de uma série de spikes de engenharia destinados a descobrir e implementar a melhor infraestrutura possível para que agentes de inteligência artificial, especialmente o OpenAI Codex, consigam compreender, navegar, investigar, modificar e validar o código-fonte do Harbour Core.

O resultado desta investigação será analisado posteriormente por outro agente de IA, que utilizará seu relatório para planejar os próximos experimentos.

Trabalhe com profundidade, autonomia e rigor técnico.

Não considere nenhuma das recomendações deste documento como uma decisão arquitetural definitiva. Questione as premissas, investigue alternativas e apresente conclusões fundamentadas em evidências.

---

# 1. CONTEXTO

Atualmente, durante trabalhos de desenvolvimento no Harbour Core, observamos que o Codex utiliza frequentemente ferramentas de pesquisa textual como grep e ripgrep, listagens de diretórios e leitura sequencial de arquivos para compreender o código.

Queremos investigar maneiras de ampliar significativamente suas capacidades de compreensão estrutural e contextual.

O Harbour Core apresenta características particularmente interessantes:

- Implementação predominantemente em C e Harbour.
- Linguagem própria de programação.
- Compilador próprio.
- Máquina virtual própria.
- Pré-processador próprio.
- Gramáticas de compilação e macros.
- Integração profunda entre C e Harbour.
- Uso intensivo de macros C.
- Uso intensivo de diretivas condicionais.
- Ponteiros para funções.
- Despacho indireto de métodos.
- Sistema de RDDs baseado em tabelas de funções.
- P-code.
- Gerenciamento próprio de memória.
- Compatibilidade histórica com Clipper e outros dialetos.
- Suporte multiplataforma.
- Código-fonte com décadas de evolução.

O objetivo de longo prazo é disponibilizar ao Codex ferramentas equivalentes ou superiores às capacidades de navegação e análise oferecidas por uma IDE moderna, complementadas por conhecimento especializado do Harbour.

Não queremos simplesmente indexar arquivos ou consumir mais contexto.

Queremos melhorar efetivamente a qualidade do trabalho de engenharia realizado pelo agente.

---

# 2. OBJETIVO PRINCIPAL DESTE SPIKE

Investigar experimentalmente a seguinte hipótese:

A utilização de ferramentas de inteligência de código baseadas em análise estrutural, especialmente clangd, Language Server Protocol e Serena MCP, pode melhorar significativamente a capacidade do Codex de trabalhar no Harbour Core.

Este spike deve determinar:

1. Quais capacidades já estão disponíveis no ambiente atual.
2. Quais capacidades estão ausentes.
3. Quais ferramentas podem ser integradas.
4. Quais ferramentas efetivamente funcionam neste repositório.
5. Quais limitações são específicas do Harbour Core.
6. Quais ganhos podem ser demonstrados experimentalmente.
7. Quais investimentos adicionais são justificáveis.

Este é um spike experimental. Não se limite a elaborar um plano ou pesquisar documentação.

Execute experimentos reais sempre que tecnicamente possível.

---

# 3. PRINCÍPIOS DE EXECUÇÃO

- Preserve integralmente o trabalho existente do usuário.
- Não descarte alterações locais.
- Não execute git reset --hard, git clean ou operações equivalentes.
- Não faça commits, pushes ou pull requests.
- Não modifique permanentemente o código-fonte do Harbour Core.
- Não faça alterações permanentes na configuração global do usuário sem autorização.
- Prefira ambientes isolados, diretórios temporários e configurações locais.
- Você pode instalar ferramentas e dependências em ambientes isolados, desde que permitido pelo ambiente.
- Não envie o código-fonte ou índices para serviços externos de processamento.
- Não utilize APIs pagas.
- Não registre credenciais ou segredos nos relatórios.
- Não modifique permanentemente o AGENTS.md durante este spike.
- Não transforme o spike em uma implementação definitiva.
- Não deixe de executar experimentos independentes caso alguma ferramenta apresente problemas.
- Documente todos os bloqueios técnicos encontrados.
- Diferencie claramente fatos observados, inferências, hipóteses e recomendações.
- Não invente resultados, métricas ou capacidades.
- Caso tenha acesso à internet, consulte documentação oficial atualizada dos projetos relevantes.
- Caso encontre uma abordagem superior às sugeridas, investigue-a.

O relatório final é obrigatório, mesmo que os experimentos falhem.

---

# 4. FASE A — DIAGNÓSTICO DO AMBIENTE

Faça um inventário do ambiente em que você está executando.

Identifique, quando disponíveis:

- Sistema operacional.
- Arquitetura.
- Shell.
- CPU.
- Memória.
- Espaço em disco.
- Modalidade de execução do Codex.
- Versão do Codex.
- Permissões disponíveis.
- Restrições de sandbox.
- Restrições de rede.
- Suporte a processos persistentes.
- Suporte a servidores MCP.
- Ferramentas MCP já configuradas.
- Ferramentas nativas de inteligência de código disponíveis ao agente.
- Configurações locais relevantes.
- Ferramentas de análise estática instaladas.

Verifique a disponibilidade e as versões de:

- git
- rg
- make
- gcc
- g++
- clang
- clangd
- llvm
- bear
- compiledb
- ctags
- cscope
- python
- uv
- uvx
- node
- npm
- harbour
- hbmk2
- hbpp
- bison
- serena

Investigue também se a versão atual do Codex já possui funcionalidades próprias de:

- Language Server Protocol.
- Code intelligence.
- Symbol navigation.
- Find references.
- Indexação de repositórios.
- Busca semântica.
- Integração com MCP.
- Memória persistente.
- Skills locais.
- Hooks.

Não presuma que as capacidades conhecidas de versões anteriores continuam iguais.

Informe o que foi efetivamente detectado e o que foi identificado apenas em documentação.

---

# 5. FASE B — INVENTÁRIO DO HARBOUR CORE

Analise o checkout real disponível.

Registre:

- Repositório.
- Branch.
- Commit SHA.
- Estado do working tree.
- Quantidade de arquivos rastreados.
- Tamanho aproximado do código.
- Distribuição por extensão.
- Distribuição por linguagem.
- Principais subsistemas.
- Arquivos gerados.
- Dependências externas.
- Bibliotecas de terceiros.
- Particularidades do sistema de build.

Quantifique, quando possível:

- Arquivos .c
- Arquivos .h
- Arquivos .prg
- Arquivos .ch
- Arquivos .hbx
- Arquivos .hbp
- Arquivos .hbc
- Arquivos .y
- Outros formatos relevantes encontrados.

Analise particularmente os diretórios:

- src/vm
- src/compiler
- src/macro
- src/pp
- src/rdd
- src/rtl
- src/common
- include
- contrib
- tests
- utils
- config

Investigue também mecanismos já existentes dentro do próprio Harbour que possam ser utilizados para gerar inteligência de código.

Exemplos:

- Catálogos de símbolos.
- Arquivos HBX.
- Informações produzidas pelo compilador.
- Saídas do pré-processador.
- Arquivos intermediários.
- Informações de depuração.
- Geração de dependências.
- Representações intermediárias.
- Gramáticas.
- Ferramentas de documentação.
- Mecanismos de introspecção.
- Recursos existentes no hbmk2.
- Ferramentas existentes em contrib e utils.

Procure oportunidades que possam ter sido ignoradas por ferramentas genéricas de análise de código.

---

# 6. FASE C — BASELINE DO CODEX

Antes de configurar novas ferramentas de inteligência de código, realize uma bateria de investigações utilizando apenas as capacidades já existentes no ambiente.

O objetivo é estabelecer uma referência para comparação.

Para cada investigação, registre:

- Estratégia utilizada.
- Ferramentas empregadas.
- Quantidade de comandos executados, quando mensurável.
- Quantidade de pesquisas realizadas.
- Quantidade de arquivos consultados.
- Volume aproximado de texto recuperado.
- Tempo decorrido, quando mensurável.
- Dificuldades encontradas.
- Ambiguidades.
- Resultado obtido.
- Grau de confiança.
- Evidências com arquivo e linha.

Não invente métricas de tokens ou tempo quando elas não estiverem disponíveis.

Caso consiga medir o volume de caracteres ou bytes recuperados, utilize isso como uma métrica independente.

## 6.1. Investigação C1 — Caminho de execução de SEEK

Investigue o caminho completo entre um comando SEEK escrito em Harbour e sua implementação em um RDD DBFCDX.

Identifique:

- Tradução no pré-processador.
- Condicionais de compatibilidade.
- Função pública Harbour.
- Implementação em C.
- Macros intermediárias.
- Estruturas utilizadas.
- Despacho indireto.
- Registro da implementação.
- Implementação efetiva no DBFCDX.
- Outros RDDs potencialmente afetados.
- Testes relacionados.

## 6.2. Investigação C2 — Gerenciamento de HB_ITEM

Investigue a função hb_itemCopy.

Identifique:

- Definição.
- Declarações.
- Referências.
- Principais consumidores.
- Dependências.
- Relações com gerenciamento de memória.
- Contagem de referências.
- Tipos especiais.
- Casos de aliasing.
- Possíveis efeitos de uma alteração em sua implementação.

Não modifique a função.

## 6.3. Investigação C3 — Compilador até a VM

Escolha uma operação simples da linguagem Harbour, como uma operação de adição.

Reconstrua seu percurso desde o código Harbour até a execução na máquina virtual.

Investigue:

- Análise sintática.
- Representação da expressão.
- Otimizações.
- Geração de p-code.
- Definição do opcode.
- Execução na VM.
- Tratamento de tipos.
- Eventuais implementações alternativas ou especializadas.
- Diferenças relevantes entre compilação normal e compilação de macros.

Use um programa mínimo e os recursos do compilador para confirmar o caminho, quando possível.

## 6.4. Investigação C4 — Garbage Collector

Investigue como o Harbour identifica e libera estruturas envolvidas em referências circulares.

Localize:

- Principais estruturas de dados.
- Funções públicas e internas.
- Pontos de entrada.
- Mecanismo de marcação.
- Mecanismo de coleta.
- Integração com HB_ITEM.
- Integração com a VM.
- Testes relacionados.

## 6.5. Investigação C5 — Impacto de alteração de uma estrutura

Escolha uma estrutura relevante da VM ou dos RDDs.

Investigue o impacto hipotético de adicionar um campo à estrutura.

Identifique:

- Definição.
- Instanciações.
- Inicializações.
- Uso de sizeof.
- Cópias de memória.
- Alocações.
- Dependências de layout.
- Possíveis implicações de ABI.
- Interfaces públicas.
- Componentes potencialmente afetados.

Não efetue a alteração.

---

# 7. FASE D — AMBIENTE DE COMPILAÇÃO

Investigue como o Harbour Core é compilado neste ambiente.

Não presuma que os comandos convencionais de outros projetos C se aplicam diretamente.

Leia a documentação e o sistema de build do próprio repositório.

Determine:

- Compilador utilizado.
- Flags reais de compilação.
- Definições do pré-processador.
- Diretórios de inclusão.
- Headers gerados.
- Dependências geradas.
- Plataformas e arquiteturas.
- Arquivos excluídos da configuração atual.
- Particularidades do GNU Make utilizado pelo Harbour.

Verifique se já existe um compile_commands.json utilizável.

Caso não exista, investigue a geração correta de uma Compilation Database.

Considere:

- Bear.
- compiledb.
- intercept-build.
- Recursos do próprio sistema de build.
- Captura de comandos de compilação.
- Outras alternativas tecnicamente superiores.

Utilize preferencialmente um ambiente isolado para construir o projeto, preservando o checkout e os artefatos existentes.

Se necessário, utilize uma cópia de trabalho temporária que represente corretamente o estado do código analisado.

Não execute uma limpeza destrutiva no checkout original.

## 7.1. Validação obrigatória

A mera existência de compile_commands.json não constitui sucesso.

Verifique:

- Quantidade de unidades de compilação registradas.
- Quantidade de arquivos C elegíveis.
- Cobertura por subsistema.
- Caminhos válidos.
- Diretórios de inclusão válidos.
- Definições corretas.
- Presença de duplicidades.
- Presença de arquivos gerados.
- Cobertura dos arquivos críticos.
- Capacidade real do clangd de analisar os arquivos.

Diferencie a cobertura da configuração de build atual da cobertura total do repositório.

Registre o tempo necessário para gerar a base de compilação.

---

# 8. FASE E — EXPERIMENTO COM CLANGD

Configure e execute o clangd sobre a base real do Harbour Core.

Consulte a documentação atualizada do clangd quando necessário.

Avalie:

- Inicialização.
- Indexação em segundo plano.
- Tempo de indexação.
- Consumo de memória.
- Consumo de CPU, quando mensurável.
- Espaço ocupado pelo índice.
- Diagnósticos.
- Erros de interpretação.
- Problemas de configuração.
- Cobertura de arquivos.

Teste as capacidades reais oferecidas pelo servidor LSP.

Inclua, quando suportadas:

- textDocument/definition
- textDocument/declaration
- textDocument/references
- textDocument/hover
- textDocument/documentSymbol
- workspace/symbol
- textDocument/implementation
- textDocument/prepareCallHierarchy
- callHierarchy/incomingCalls
- callHierarchy/outgoingCalls
- textDocument/typeDefinition

Se necessário, desenvolva um cliente LSP experimental e temporário em Python, utilizando JSON-RPC e comunicação stdio.

Esse cliente deve ser suficientemente funcional para:

- Inicializar o servidor corretamente.
- Abrir documentos.
- Aguardar a indexação necessária.
- Consultar capacidades anunciadas.
- Executar consultas.
- Tratar notificações.
- Registrar resultados.
- Encerrar corretamente o servidor.

Não considere o experimento bem-sucedido apenas porque o processo clangd foi iniciado ou porque clangd --check foi executado.

Estamos interessados na navegação efetiva entre símbolos e arquivos.

## 8.1. Casos específicos a investigar

Teste a capacidade de compreender:

- Funções C convencionais.
- Funções definidas por HB_FUNC.
- HB_FUNC_STATIC.
- HB_FUNC_TRANSLATE.
- Macros aninhadas.
- Macros SELF_* dos RDDs.
- Macros SUPER_* dos RDDs.
- Ponteiros para funções.
- Tabelas de métodos.
- Estruturas HB_ITEM.
- Estruturas dos RDDs.
- Condicionais de compilação.
- Funções static com nomes semelhantes em arquivos diferentes.
- Headers compartilhados.
- Código gerado.

Identifique claramente onde o clangd apresenta resultados precisos, incompletos ou incorretos.

---

# 9. FASE F — EXPERIMENTO COM SERENA MCP

Investigue a versão atual do projeto Serena.

Referências iniciais:

https://github.com/oraios/serena

https://oraios.github.io/serena/

Confirme as instruções atuais de instalação e integração com o Codex.

Tente configurar o Serena em ambiente isolado para o Harbour Core, utilizando seu suporte a C/C++ e clangd.

Investigue:

- Configuração do projeto.
- Seleção de linguagem.
- Detecção da raiz.
- Utilização do compile_commands.json.
- Exclusão de arquivos irrelevantes.
- Indexação.
- Cache.
- Memória persistente.
- Contexto específico para Codex.
- Configuração MCP.
- Necessidade de reiniciar a sessão.
- Comportamento em repositórios grandes.
- Comportamento com múltiplas linguagens.

Verifique as funcionalidades reais disponíveis na versão instalada, especialmente operações equivalentes a:

- find_symbol
- find_referencing_symbols
- get_symbols_overview
- search_for_pattern
- find_file
- Navegação por símbolos.
- Consulta de hierarquia.
- Memórias de projeto.

Não presuma que esses nomes ou capacidades continuam disponíveis na versão atual.

Caso a sessão atual do Codex não permita anexar novos servidores MCP dinamicamente, não interrompa o experimento.

Utilize um cliente MCP temporário ou outra interface suportada para testar diretamente as ferramentas expostas pelo Serena.

Diferencie explicitamente:

1. Serena instalado.
2. Serena inicializado.
3. Serena conectado ao clangd.
4. Serena retornando respostas corretas.
5. Serena utilizável diretamente pela sessão atual do Codex.
6. Serena utilizável automaticamente em sessões futuras.

Não confunda essas etapas.

Avalie também se a utilização direta de um cliente clangd/LSP seria mais simples, eficiente ou confiável que o Serena neste projeto.

---

# 10. FASE G — BENCHMARK COMPARATIVO

Repita as investigações da Fase C utilizando os recursos adicionais disponíveis.

Compare, quando possível:

A. Ferramentas textuais tradicionais.

B. clangd através de um cliente LSP.

C. Serena MCP.

D. Estratégia híbrida combinando as ferramentas.

Construa uma matriz de resultados.

Avalie:

- Precisão.
- Cobertura.
- Completude.
- Falsos positivos.
- Falsos negativos conhecidos.
- Facilidade de navegação.
- Número de operações.
- Volume de informações retornadas.
- Tempo de resposta.
- Consumo de recursos.
- Capacidade de localizar referências.
- Capacidade de compreender macros.
- Capacidade de identificar chamadas indiretas.
- Capacidade de compreender relações Harbour/C.
- Utilidade prática para o Codex.
- Complexidade operacional.
- Manutenção necessária.

## 10.1. Rigor experimental

Considere que, após realizar a baseline, você já conhecerá parte das respostas.

Não atribua automaticamente a uma ferramenta um ganho causado pelo conhecimento adquirido anteriormente.

Para reduzir esse viés:

- Utilize consultas reproduzíveis.
- Registre consultas e resultados brutos relevantes.
- Compare símbolos e relações efetivamente recuperados.
- Utilize casos adicionais ainda não investigados.
- Considere a diferença entre cache frio e cache aquecido.
- Quando possível, utilize processos ou sessões independentes.
- Diferencie resultados produzidos pela ferramenta de conclusões reconstruídas pelo agente.
- Valide respostas contra o código-fonte.
- Não use a busca textual como verdade absoluta para medir referências.
- Não apresente percentuais de precisão ou cobertura sem uma referência verificável.

Adicione pelo menos cinco casos de teste adicionais de sua escolha que representem dificuldades reais desse repositório.

Quando não for possível produzir uma comparação quantitativa confiável, apresente uma comparação qualitativa fundamentada.

---

# 11. FASE H — INVESTIGAÇÃO DE ALTERNATIVAS

Faça uma investigação exploratória de outras soluções potencialmente melhores.

Não é obrigatório instalar todas elas neste primeiro spike.

Considere projetos e tecnologias como:

- Recursos nativos atuais do Codex.
- Sourcegraph.
- SCIP.
- LSIF.
- Tree-sitter.
- Universal Ctags.
- Cscope.
- GNU Global.
- Aider Repo Map.
- Repomix.
- CodeGraphContext.
- GitNexus.
- Codebase Memory MCP.
- Outros servidores MCP de análise de código.
- Outros projetos recentes de code intelligence para agentes.
- GitHub Code Search.
- GitHub Copilot semantic indexing.
- Bancos de grafos.
- Indexação vetorial.
- Busca híbrida.
- Analisadores específicos de Harbour.
- Servidores LSP existentes para Harbour.

Verifique a existência, manutenção e capacidades atuais dos projetos antes de recomendá-los.

Considere principalmente:

- Suporte real a C.
- Suporte real a Harbour.
- Extensibilidade.
- Capacidade de criação de parsers personalizados.
- Suporte a macros.
- Suporte a execução local.
- Integração com Codex.
- Uso de MCP.
- Custo operacional.
- Dependências.
- Necessidade de serviços externos.
- Licenciamento.
- Manutenção.
- Atualização incremental do índice.
- Compatibilidade com múltiplas plataformas.

Não escolha uma ferramenta com base apenas em estrelas do GitHub, popularidade ou alegações promocionais.

Diferencie ferramentas efetivamente testadas de ferramentas avaliadas apenas documentalmente.

---

# 12. FASE I — OPORTUNIDADES ESPECÍFICAS DO HARBOUR

Investigue conceitualmente a possibilidade de desenvolver um indexador especializado em Harbour Core.

Por enquanto, não implemente uma solução completa.

Avalie se seria tecnicamente viável extrair automaticamente relações como:

- FUNCTION Harbour → definição.
- PROCEDURE Harbour → definição.
- Função Harbour → HB_FUNC em C.
- HB_FUNC_TRANSLATE → implementação original.
- Comando Harbour → regra do pré-processador.
- Regra do pré-processador → funções utilizadas.
- SELF_* → membro da tabela de métodos.
- Membro da tabela → implementações dos RDDs.
- Opcode → geração pelo compilador.
- Opcode → execução pela VM.
- Estrutura → funções consumidoras.
- API pública → implementação.
- Função → testes relacionados.
- Símbolo → histórico Git.

Investigue especificamente a possibilidade de reutilizar:

- O próprio pré-processador Harbour.
- O próprio compilador Harbour.
- As gramáticas existentes.
- APIs internas de compilação.
- Informações de símbolos.
- Arquivos HBX.
- Saída pré-processada.
- Informações de debug.
- P-code.
- Arquivos C gerados pelo compilador Harbour.

Analise se o próprio Harbour pode ser utilizado como fonte de informação estrutural para agentes de IA.

Avalie as vantagens e limitações de:

1. Expressões regulares especializadas.
2. Parser próprio.
3. Tree-sitter.
4. Reutilização do compilador.
5. Instrumentação do compilador.
6. Instrumentação da VM.
7. Análise do código C gerado.
8. Integração com clangd.
9. Estratégia híbrida.

Faça recomendações baseadas nas características reais encontradas no checkout.

---

# 13. FASE J — AUTOAVALIAÇÃO DO CODEX

Esta etapa é particularmente importante.

Avalie sua própria experiência como agente trabalhando neste repositório.

Responda com base nas dificuldades efetivamente observadas durante o spike.

1. Quais informações foram mais difíceis de obter?
2. Em quais situações você precisou realizar pesquisas excessivas?
3. Quais relações foram difíceis de reconstruir?
4. Quais informações consumiram contexto sem agregar valor?
5. Quais ferramentas reduziram seu esforço?
6. Quais ferramentas acrescentaram ruído?
7. Em quais situações grep ou ripgrep foram superiores?
8. Em quais situações a navegação estrutural foi superior?
9. Quais informações você gostaria de receber automaticamente ao abrir este projeto?
10. Quais ferramentas especializadas você gostaria de poder invocar?
11. Quais limitações são inerentes à arquitetura do Harbour?
12. Quais limitações são decorrentes das ferramentas disponíveis?
13. Qual seria a melhor maneira de preservar conhecimento entre sessões?
14. Que documentação poderia ser gerada automaticamente?
15. Qual infraestrutura proporcionaria o maior ganho de produtividade?
16. O que você faria se tivesse liberdade para redesenhar completamente este ambiente de desenvolvimento?
17. Que premissas deste prompt você considera equivocadas?
18. Existe alguma alternativa que não consideramos e que merece prioridade?

Não tente confirmar as expectativas do usuário.

Se o resultado indicar que determinadas ferramentas oferecem pouco benefício, diga isso claramente.

---

# 14. ENTREGÁVEIS OBRIGATÓRIOS

Produza um relatório completo em português do Brasil, em Markdown.

Nome do arquivo:

SPIKE-01-HARBOUR-CODE-INTELLIGENCE.md

Salve-o em um diretório apropriado para experimentos, preferencialmente fora dos arquivos versionados do Harbour Core.

Informe seu caminho absoluto ao finalizar.

O relatório deve ser autossuficiente, pois será analisado por outro agente de IA que não terá acesso direto a esta sessão.

Inclua as seguintes seções:

## 14.1. Resumo executivo

Principais descobertas, conclusões e recomendação.

## 14.2. Ambiente experimental

Versões, sistema, permissões e limitações.

## 14.3. Caracterização do repositório

Commit, estatísticas, arquitetura e particularidades.

## 14.4. Capacidades originais do Codex

Ferramentas disponíveis antes do experimento.

## 14.5. Baseline

Resultados detalhados das investigações iniciais.

## 14.6. Sistema de compilação

Como o Harbour foi compilado e como a Compilation Database foi obtida.

## 14.7. Experimento com clangd

Configuração, resultados reais e limitações.

## 14.8. Experimento com Serena

Configuração, resultados reais e limitações.

## 14.9. Benchmark comparativo

Tabelas, métricas, exemplos, evidências e limitações metodológicas.

## 14.10. Casos de sucesso

Consultas em que as ferramentas trouxeram benefícios claros.

## 14.11. Casos de falha

Consultas em que as ferramentas falharam ou produziram resultados incompletos.

## 14.12. Alternativas identificadas

Projetos, fontes consultadas e avaliação crítica.

## 14.13. Inteligência especializada em Harbour

Oportunidades identificadas no próprio código-fonte.

## 14.14. Autoavaliação do agente

Respostas às perguntas da Fase J.

## 14.15. Arquitetura recomendada

Arquitetura proposta com diagrama Mermaid, se apropriado.

## 14.16. Procedimento reproduzível

Todos os comandos e configurações necessários para reproduzir os melhores resultados.

Quando houver scripts necessários, forneça seus conteúdos completos ou seus respectivos arquivos.

## 14.17. Custos e benefícios

Complexidade, manutenção, recursos computacionais e benefícios observados.

## 14.18. Alterações realizadas no ambiente

Arquivos criados, ferramentas instaladas, configurações modificadas, processos iniciados e procedimento de remoção.

## 14.19. Questões em aberto

Dúvidas técnicas que ainda precisam de investigação.

## 14.20. Recomendação para o SPIKE 02

Proponha o próximo experimento com maior valor esperado, com base nos resultados reais deste spike.

Não presuma antecipadamente que o próximo spike deverá ser sobre embeddings ou um indexador próprio.

## 14.21. Registro de evidências

Inclua referências ao código-fonte com caminhos e linhas, comandos executados, resultados relevantes e referências externas consultadas.

## 14.22. Handoff para o próximo agente

Produza uma seção final destinada especificamente a outro agente de IA que receberá este relatório.

Inclua:

- O que foi comprovado.
- O que foi refutado.
- O que permanece desconhecido.
- Quais decisões já possuem evidências suficientes.
- Quais decisões precisam de experimentação adicional.
- Quais experimentos não devem ser repetidos sem uma nova hipótese.
- Quais artefatos podem ser reaproveitados.
- Quais restrições do ambiente precisam ser consideradas.
- Sua recomendação técnica independente.

---

# 15. ARTEFATOS EXPERIMENTAIS

Preserve, quando forem úteis para reprodução:

- Scripts experimentais.
- Configurações locais.
- Clientes LSP ou MCP desenvolvidos.
- Consultas de benchmark.
- Resultados estruturados.
- Estatísticas.
- Exemplos de respostas.
- Logs relevantes, sem informações sensíveis.

Organize esses artefatos em um diretório próprio.

Evite incluir índices binários volumosos, dependências instaladas, caches e cópias desnecessárias do código-fonte no material destinado à análise posterior.

Se houver múltiplos artefatos, gere também um arquivo ZIP contendo o relatório e os arquivos necessários para reprodução.

O relatório principal deve continuar disponível separadamente.

---

# 16. CRITÉRIOS DE CONCLUSÃO

O spike estará concluído quando:

- O ambiente estiver diagnosticado.
- O repositório estiver caracterizado.
- A baseline tiver sido realizada.
- A geração da Compilation Database tiver sido investigada.
- O clangd tiver sido efetivamente testado ou houver um bloqueio técnico documentado.
- O Serena tiver sido efetivamente testado ou houver um bloqueio técnico documentado.
- As capacidades originais e adicionais tiverem sido comparadas.
- As particularidades do Harbour tiverem sido investigadas.
- As alternativas relevantes tiverem sido avaliadas.
- O relatório completo estiver produzido.
- Os artefatos relevantes estiverem organizados.
- A integridade do trabalho original do usuário estiver verificada.

Ao terminar, apresente no chat:

1. Um resumo executivo.
2. As cinco descobertas mais importantes.
3. Sua recomendação principal.
4. O que mudou em sua capacidade de trabalhar neste repositório.
5. O caminho absoluto do relatório.
6. O caminho do arquivo ZIP, se produzido.
7. A recomendação para o próximo spike.

Não encerre a tarefa após apresentar um plano.

Execute o spike de ponta a ponta.

A qualidade das evidências e das conclusões é mais importante que a confirmação das hipóteses iniciais.

# 17. DIRETRIZ ADICIONAL — EFICIÊNCIA ECONÔMICA E CONSUMO DE CONTEXTO

Este projeto também tem como objetivo descobrir a melhor relação
entre custo, qualidade e produtividade no uso de agentes de IA.

Execute este spike com eficiência no consumo de tokens e contexto.

- Evite leituras integrais de arquivos grandes quando consultas
  direcionadas forem suficientes.
- Evite recuperar repetidamente informações já obtidas.
- Utilize scripts para processar grandes volumes de dados e retorne
  ao modelo apenas os resultados relevantes.
- Prefira estatísticas agregadas a listagens extensas.
- Salve resultados volumosos em arquivos intermediários.
- Evite imprimir logs completos de compilação.
- Não utilize subagentes sem necessidade demonstrável.
- Evite pesquisas externas redundantes.
- Reaproveite resultados intermediários.
- Preserve a profundidade e a qualidade técnica da investigação.

Inclua no relatório final uma seção adicional:

## 17.1. Eficiência econômica e consumo de contexto

Informe, quando mensurável:

- Modelo utilizado.
- Esforço de raciocínio utilizado.
- Tempo total de execução.
- Tokens de entrada.
- Tokens de entrada em cache.
- Tokens de saída.
- Créditos consumidos.
- Número de chamadas de ferramentas.
- Quantidade de arquivos consultados.
- Operações que mais consumiram contexto.
- Operações que poderiam ser automatizadas.
- Oportunidades de redução de custo em investigações futuras.

Não invente métricas indisponíveis.

Avalie também quais etapas deste spike poderiam ser executadas
por modelos mais econômicos e quais etapas justificariam a
utilização de um modelo de maior capacidade de raciocínio.

Registre explicitamente questões que permaneceram difíceis de
resolver e que merecem revisão independente por outro modelo.

O objetivo é permitir que um modelo mais avançado revise
seletivamente os resultados sem precisar repetir toda a investigação.