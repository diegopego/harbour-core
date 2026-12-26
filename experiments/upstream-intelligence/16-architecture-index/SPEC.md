# Upstream 16 — Consolidação da arquitetura e prova de indexação

Execute em português, sem subagentes. Diego quer trabalhar no Harbour Core com uma ferramenta de inteligência de código que obtenha suas decisões do próprio compilador e possa ser consultada pelo Codex. Após os Upstreams 01–15, interrompa a ampliação de cobertura semântica. Decida o que conservar, substituir, separar ou descartar. Entregue uma arquitetura fundamentada e um protótipo executável que teste as decisões mais arriscadas. Nada no laboratório é sagrado. Não inicie a implementação de produção.

## 1. Git e ambiente

- Confira instruções aplicáveis, status, índice, ignorados, histórico, remotos e destino de push. No checkout atual crie experiment/upstream-16-architecture-index a partir de experiment/upstream-15-harbour-c no SHA bb244415ac1c891d560bb60d8b78187621634937. Retome só se compatível. Preserve índice, alterações locais, branches e experimentos. Sem reset, clean, stash automático, rebase, clone, worktree, git archive, exportação ou cópia da árvore e sem laboratório oculto. Não sobrescreva dados em conflito.
- Preserve a atualização de SPIKE-MAIN.md da raiz feita por Diego. Copie os bytes para experiments/upstream-intelligence/16-architecture-index/SPEC.md e confira com cmp. Raiz e entregas entram no mesmo commit. Demais alterações apenas nessa pasta do 16. Não edite os spikes, índices anteriores, AGENTS.md, fontes do Core, headers ou build instalado.
- Confira a proveniência contra harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53. Use o checkout por referência. Não assuma que seu HEAD identifica sozinho todas as entradas de uma compilação. Não rode reprodutores que exportem a árvore nem toda a série anterior. Nenhuma instalação global.
- Em toda execução e reprodução use área privada de mktemp -d /tmp/hb-up16.XXXXXXXX com trap EXIT e sinais preservando status ou equivalente. Direcione caches, temporários, bancos, trilhas e builds experimentais à área privada. Desative bytecode Python. Remova apenas a área criada, inclusive em erro. Compare checkout, índice e ignorados antes e depois. Demonstre persistência reabrindo o banco em outro processo antes da limpeza. O reprodutor padrão deve deixar o checkout intacto.
- Reutilize os fatos publicados por referência, inclusive JSONs compactados. Se um teste exigir nova coleta, use somente o build temporário compatível dos spikes anteriores, com cópias individuais indispensáveis em /tmp. Sem novo ponto de instrumentação ou execução de programas reais. Não ressuscite a AST exploratória. Não reproduza em Python ou qualquer outra linguagem o lexer, PP, gramática, pilha de reduções, regras de resolução do Harbour ou C, linker ou VM. Transformações de dados estruturados, validações, consultas e automação são permitidas.
- Não faça comparações com grep ou regex, avaliações de modelos, pilotos, servidor MCP, extensão de editor, banco vetorial ou indexação integral do Core neste spike.

## 2. Auditoria e decisão arquitetural

Antes de escolher o formato, leia os relatórios 01–15 da série upstream, inspecione as implementações e exemplos de dados que fundamentam as decisões. Registre em EXPERIMENTS.md hipóteses, critérios de refutação e testes de aceitação independentes da implementação. Diferencie fato observado, proposta, hipótese e limite. Cite caminhos e pontos do código oficial e experimental.

- Em ARCHITECTURE.md inclua inventário por capacidade. Para cada uma indique ponto nativo, evidência, limites, dependências transitivas e decisão de preservar, reescrever, isolar, adiar ou eliminar. Identifique acoplamentos a fixtures, IDs locais, caminhos de Linux/GCC, geradores Bison, versões de ferramentas, scripts encadeados e hashes fixos. Separe a técnica demonstrada do código provisório que a implementou.
- Proponha fronteiras entre compilador oficial, observador opcional, transporte de eventos, normalização, armazenamento, validação de atualidade e consultas locais. Compare alternativas concretas de integração nativa quanto a manutenção, risco de drift, ABI, paridade, reentrância, isolamento entre processos e custo de atualização do upstream. Recomende uma, com justificativa e condição que levaria a rever a decisão. Trate a eventual contribuição ao Harbour oficial como decisão futura, sem publicar fora do fork.
- Compare ao menos duas representações plausíveis do índice, incluindo um armazenamento relacional com índices e uma opção baseada em arquivos estruturados. Escolha uma para a prova. SQLite local via biblioteca disponível é uma opção de baixo atrito, não uma obrigação de produção. Especifique o que seria implementado em C, Harbour ou ferramentas auxiliares e por quê. Não deixe a escolha da linguagem do protótipo decidir a da solução final.
- Mostre como uma coleta futura poderá indexar uma unidade arbitrária a partir da invocação real do build, sem depender de editar uma lista de fixtures ou fixar hashes à mão. Identifique o trabalho ainda necessário para unificar observadores e evitar uma cadeia de executáveis experimentais. Não apresente importação de instantâneos como análise atual de qualquer PRG.

## 3. Contrato mínimo de dados

Produza contrato versionado, esquema executável e exemplos. Modele somente o suficiente para provar as consultas, descrevendo extensões sem criar dezenas de tabelas vazias.

- Distinguir documento, versão dos bytes, linguagem e região, unidade de compilação, perfil efetivo, execução de análise, configuração de build e ligação. Suportar múltiplas unidades por arquivo, arquivos compartilhados por unidades e entradas sem caminho físico. Definir coordenadas de bytes [início,fim), linhas, colunas, codificação, normalização e revisão por conteúdo.
- Registrar opções, ordem de includes, defines, regras e estado observável do PP, dependências consumidas, identidade de compilador/observador e formatos. Incluir resolução de includes quando possível. Tratar lacunas de manifesto como limites de atualidade. Registrar o risco de um novo arquivo sombrear um include antigo sem mudar seu hash.
- Separar ocorrência física, token expandido, cadeia de expansão, contribuição ordenada simples, composta ou parcial, expressão nativa, evento de resolução, declaração, símbolo, função proprietária, bloco e captura. Preservar multiplicidade e fusões. Não usar endereço, número de sequência, slot ou nome como chave global. Distinguir identidade local à coleta de identidade reproduzível. Não inventar identidade persistente através de edições.
- Distinguir chamada direta, tomada de referência, envio de mensagem, código emitido para instalação, alvo dinâmico, símbolo sem definição local, fornecedor candidato, fornecedor selecionado e efeito efetivamente observado em execução. Para C, separar fonte original, macro, C gerado, objeto, relocação, archive, membro, link e build. Não generalizar ELF x86-64, DWARF, GCC ou GNU ld como requisitos universais.
- Preservar rastreabilidade até a evidência original, incluindo caminho, versão do esquema, hash e localizador de registro. Não fundir declarações ou eventos de spikes diferentes por semelhança. Se duas coletas não puderem ser reconciliadas com segurança, exponha-as separadamente e justifique. Uma consulta pode agregar projeções compatíveis sem declarar identidade entre seus objetos nativos.
- Estados distintos para confirmado, parcial, desconhecido, fora de cobertura, inativo sob perfil comprovado, histórico, desatualizado, inválido e sem observações no recorte. Separe estado da coleta, validade da revisão e grau de prova de cada relação. Uma lacuna de acesso não apaga uma declaração comprovada. Um resultado vazio não autoriza concluir ausência global ou segurança de renomeação.

## 4. Restrições de evolução trazidas por Diego

Trate as notas seguintes como testes de extensibilidade do contrato. Procure evidências no checkout oficial para qualificar cada uma. Onde faltarem evidências, marque hipótese a confirmar. Não dedique novos spikes ou implemente suporte completo agora.

1. Geração de C pelo Harbour. Identifique no checkout as opções e variantes relevantes, distinguindo C emitido, código C nativo do Core e regiões C embutidas em PRG. Considere a possibilidade de assembly e registre exatamente o mecanismo e a plataforma se comprovados. Não presuma uma sintaxe Harbour própria de assembly.
2. Compilação de texto durante a execução. Investigue as APIs oficiais de compilação em memória e carregamento de módulos e represente unidade virtual, versão dos bytes quando disponível, origem geradora, configuração e ciclo de vida. Diferencie compilação de unidade, macrocompilação, Eval e codeblocks. Não execute conteúdo dinâmico para este teste.
3. Macroblocks e detached locals. Separe a hipótese indicada pelo operador das capturas de codeblocks já comprovadas no 12. Indique o que falta observar na compilação e na VM. Não atribua automaticamente aos macroblocks a semântica observada nos blocos comuns.
4. Recursos e escopos avançados do PP. Preveja estados de regra com validade contextual, efeitos de ordem, inclusão, definição, remoção e restauração. Mostre por que caminho e hash do arquivo isolado podem ser insuficientes.
5. Demonstre em testes de contrato pelo menos uma unidade em memória sem caminho, um documento com regiões de linguagens distintas e uma entrada compartilhada sob dois contextos de PP. Dados sintéticos ficam claramente marcados e separados das evidências reais. Não transforme notas de evolução em fatos de compilação.

## 5. Prova executável de indexação

Implemente o menor percurso completo: importar fatos nativos publicados → validar → persistir → reabrir em processo independente → consultar → invalidar seletivamente → atualizar → consultar novamente. CLI local com saída compacta e JSON opcional ou equivalente. O banco deve ser reconstruível. Evite um despachante que apenas chame as CLIs antigas ou releia os JSONs completos por consulta. Deixe a prova de origem bruta recuperável sob demanda. Não exija que o usuário conheça IDs internos. Os adaptadores podem ser específicos de versões do esquema, nunca das respostas. Não codifique nomes ou linhas do gabarito no importador ou nas consultas.

Use amostras reais mínimas de 11 a 15 e evidências anteriores quando necessário. Preserve pelo menos uma consulta de cada frente abaixo no mesmo índice, com escopo de coleta explícito. Importe os registros da unidade/perfil necessários de modo genérico e mantenha um caso de controle fora dos alvos usados durante o desenvolvimento.

- 11, alert.prg: a inversa de s_lNoAlert deve preservar os sete usos em três funções e a distinção do perfil sem HB_CLP_UNDOC. Na linha 113, preserve separadamente RW, acesso indeterminado e R.
- 12, dbedit.prg:97: nRecs próprio do bloco e lAppend capturado do LOCAL da linha 67. Não confunda descritor e declaração.
- 13, dbedit.prg:97: ligar Skipped à declaração na linha 367, preservando o proprietário lexical do bloco. Em um controle separar chamada e @Funcao(). Não faça uma junção entre IDs locais do 12 e do 13 sem prova.
- 14, tgetlist.prg:206: preservar a ordem física distinta da ordem das operações NPOS, SETTLE e _NPOS. Recuperar a implementação ligada ao código de instalação de Settle, manter destino dinâmico desconhecido e os perfis separados. Exibir os fragmentos físicos ordenados de uma implementação gerada.
- 15, alert.prg: quatro usos, duas entradas externas compartilhadas, definições HB_FUNC, elos de ligação e distinção entre o wrapper HB_GTALERT e a rotina C interna hb_gtAlert. No controle BridgeProbe, conservar as duas ligações do mesmo objeto com fornecedores diferentes. A consulta sem build não pode escolher um deles arbitrariamente.

Se um adaptador não conseguir importar uma relação, preserve evidência e motivo. Não substitua o teste por uma tabela manual. Registre explicitamente o que ficou em aberto e prossiga com as provas independentes.

## 6. Atualização, integridade e desempenho

- Teste reimportação idempotente, colisão de IDs entre unidades, perfis e versões de coleta, revisão errada, entrada incompleta, aresta removida, corrupção detectável e interrupção durante atualização. Uma atualização falha não pode publicar um índice parcialmente substituído. Separe a última análise válida do estado atual do fonte.
- Use entradas temporárias pequenas ou sobreposição de leitura injetada em testes. Não edite o checkout. Simule alteração só de um PRG, só de um CH compartilhado, mudança de define ou ordem de include, alteração de arquivo C ou header e troca só de fornecedor/ordem de link com o PRG intacto. Demonstre o conjunto invalidado e o que permanece reutilizável por camada. Se as dependências publicadas forem insuficientes, invalide conservadoramente e assinale a incerteza. Não confunda invalidar um elo de build com apagar os fatos da fase Harbour.
- Demonstre ao menos uma atualização legítima com dois conjuntos de fatos já medidos, como os provedores alternativos do 15. Para alteração de fonte sem nova coleta, recuse a projeção atual e preserve a histórica. Não invente novos fatos para satisfazer o teste. Declare se o protótipo já reanalisa fontes ou só ingere fatos.
- Valide consultas com gabarito independente, incluindo abstenções. Compare com os fatos originais. Meça tamanho dos insumos, índice, contagens por tipo, tempo de carga, reabertura, consultas e atualização na amostra. Registre ambiente, rodadas, unidades e limites. Execute duas reproduções em áreas vazias. Compare projeções determinísticas separadas dos tempos. Não estime créditos nem extrapole para o Core inteiro.

## 7. Conclusão e publicação

Entregue SPEC.md, BASE.md, EXPERIMENTS.md, ARCHITECTURE.md, contrato e esquema versionados, README.md, REPORT.md, reprodutor de comando único, CLI, adaptadores, testes e results/ compactos. Inclua diagrama das fronteiras, matriz de capacidades e decisões, riscos conhecidos e critérios de aceitação para uma primeira implementação utilizável. Abra o relatório com o que já funciona em um único índice e o que falta para analisar um PRG novo ou editado. Liste componentes reaproveitáveis e dívidas técnicas com impacto. Recomende a menor próxima entrega e justifique. Não inicie outra etapa, não declare a arquitetura definitiva e não converta automaticamente cada pendência em outro spike.

Registre a configuração declarada pelo operador. Confira limpeza e diff completo. Não versione cópias dos índices históricos, bancos gerados, fontes integrais do Core, objetos, binários, mapas brutos, dados pessoais, segredos ou trilhas volumosas. Execute na raiz:

    git add -- SPIKE-MAIN.md experiments/upstream-intelligence/16-architecture-index/
    git diff --cached --stat -- SPIKE-MAIN.md experiments/upstream-intelligence/16-architecture-index/
    git diff --cached --check -- SPIKE-MAIN.md experiments/upstream-intelligence/16-architecture-index/

Revise o conteúdo staged e faça um único commit preservando alterações staged alheias:

    git commit --only -m "Upstream 16: arquitetura e prova de indexação" -- SPIKE-MAIN.md experiments/upstream-intelligence/16-architecture-index/

Confirme que o diff contra a base contém somente a especificação da raiz e a pasta do 16, e que SPEC.md coincide com SPIKE-MAIN.md no commit. Com autorização no prompt confira destino efetivo e publique só experiment/upstream-16-architecture-index no fork diegopego/harbour-core por push normal explícito sem force ou tags. Não altere upstream, branches anteriores ou principais. Pare em divergência. Confirme SHA remoto e devolva links permanentes da arquitetura, relatório, contrato, testes e resultados, com comandos de reprodução e consulta.
