# HBCI · Plano 2 · Etapas 61–95 após a investigação 8B

## Ponto de partida e objetivo

Base do Ciclo 9 em diegopego/harbour-core, experiment/hbci-60a-60e-architecture, SHA 9a43d6ce7b02ccb08bf6a0ad23f38eb1df8eeab7. O 8B encerrou a comparação inicial. As etapas 46–60 estão arquivadas no fim. Só o lote autorizado pelo operador pode ser executado.

Até a etapa 95 queremos que Codex e programadores Harbour consigam explicar, modificar e verificar código real do Core e de aplicações PRG/CH. A ferramenta deverá justificar de onde vem cada conclusão e continuar útil para código tradicional sem exigir adoção das extensões opcionais propostas por Diego.

## Uma referência de planejamento

- Na adoção, este conteúdo substitui PLANO-HBCI-2.md na raiz. Não mantenha dois planos ativos. PLANO-HBCI.md permanece histórico. Conserve o histórico Git e todas as especificações concluídas.
- O registro permanente em experiments/upstream-intelligence/hbci/HBCI-ARCHITECTURE.md guarda princípios e decisões aprovadas. Mantenha nele a autoria de Diego. Hipóteses, alternativas e resultados experimentais ficam em DECISIONS.md. Só registre uma escolha definitiva após a revisão correspondente.
- O SPEC.md de cada ciclo fixa a tarefa aceita. SPIKE-MAIN.md espelha apenas a especificação ativa. Antes de substituí-lo, reproduza o ciclo anterior, fixe seu SPEC no mecanismo histórico por SHA e teste que uma alteração indevida continua sendo recusada.
- Cada PROGRESS.md começa com etapa atual, próximo teste, impedimentos e último commit confirmado. Ao retomar, confira esses dados com Git. Cada REPORT.md termina com o que mudou, riscos transferidos, recomendação de continuidade e impacto nas etapas restantes. Não repita experimentos aprovados salvo regressão ou mudança de premissa.
- Após 8B, anote no primeiro commit autorizado do ciclo seguinte o SHA fechado, a decisão de Diego, alternativas descartadas e evidência que motivaria reconsideração. Repita em revisões posteriores apenas para mudanças reais. Deixe o SHA de fechamento no relatório da sessão ou no commit seguinte, sem autorreferência.

## Ciclo 8B · 60a-60e-architecture

Investigação encerrada. Consulte experiments/upstream-intelligence/60a-60e-architecture/{REPORT,AUTHORITY,DECISIONS,DEBT,SPEC}.md e results/ para o escopo das provas. Preserve a referência HBCI 0.8.0 no SHA 37ca197f380ec376ba3cae009e69be593e02efa0. O 8B é laboratório, não versão substituta.

| Etapa | Decisão a fundamentar | Evidência de aceite |
|---|---|---|
| 60A | Quem decide cada fato e onde há duplicação? | Mapa de autoridade, contagem de compilações e referência 0.8.0 reproduzível |
| 60B | Uma API modular somente de leitura evita reconstrução? | Dois consumidores, análise local efetiva, produtos equivalentes, isolamento e recuperação de erros |
| 60C | Como formar a visão do projeto real? | hbmk2, HBP/HBM/HBC, Make, PRG isolado, perfis, ordem de link e prova conjunta de MyFunc/MyFunc1 ou elo ausente |
| 60D | O que vale persistir? | Resumos entre processos, invalidação diferencial, cadeia maior que oito chamadas e recursão por ponto fixo com limites explícitos |
| 60E | O que adotar em cada carga? | Compare controle desligado, A atual, B integrada e C incremental com 0, 1, 10 e 100 consultas, inclusive custos de edição |

### Direção para 61–95, efetiva quando adotada por Diego

60A e 60C demonstrados no recorte. 60B, 60D e 60E parciais. A seleção de MyFunc e MyFunc1 no mesmo produto GNU ELF foi comprovada. A composição de resumos ainda usa candidato único em parte do protótipo. Não confunda as duas evidências.

Adote uma transição híbrida reversível. A continua operacional e referência de cobertura. Use B seletivamente para fatos locais emitidos pelo compilador onde a informação surge, com API de leitura por contexto. Reutilize a ideia de C para resumos e invalidação fora do frontend quando a paridade e o custo justificarem. Preserve o hbmk2 como coordenador de primeira classe e Make como caminho real do Core. Consultas refinam e explicam. Não promova o interpretador linear de B a fonte de verdade. Não fixe linguagem de implementação definitiva.

**Critérios adicionais para o Ciclo 9**

- 61 — Demonstre um fato local sobre referência obtido na compilação real e sua integração reversível com A. Compare com VM em fixture controlada. Se a informação já tiver sido perdida, registre em que ponto adquiri-la. Conte processos e compilações separadamente.
- 62 — Propague relações de identidade sem fundir chamadas independentes. Exija prova no mesmo produto antes de tratar uma dependência externa como certa. Um único candidato permanece condicional. Teste candidato único sem link, link incompatível e provedor alternativo.
- 63 — Em paralelo aos ensaios de escopo, valide atualidade para alterações no mesmo segundo, remoção de provedor e CH transitivo. Compare com rebuild limpo. Use hashes e composição efetiva da receita. Na ausência de dependência confiável, invalide conservadoramente. Não trate o timestamp ou o sucesso de uma chamada ao hbmk2 como prova isolada.
- 64 — Use debugger e profiler do Core como fontes de investigação quando aplicável. Confira VM, macrocompilador e testes antes de criar novo mecanismo. Registre limitações. Cobertura de código permanece oportunidade futura.
- 65 — Teste um resumo de efeito entre processos com reuso ou invalidação explicados. Verifique equivalência com coleta limpa, retorno em ramo e recursão limitada. Compare custo com mesma consulta, payload, processo e evidência. Não exija migração completa do cache. Preserve cliente Harbour, CLI e exemplos para Codex.

**Disciplina até a etapa 95**

Antes de introduzir um mecanismo procure precedentes nas ferramentas nativas de Harbour e C, exemplos, bibliotecas e testes. Se disponível, consulte o glossário independente em llm-knowledge como orientação e confirme cada alegação nos fontes da revisão ativa. Não espere sua conclusão nem altere seu repositório. O mapa é uma frente paralela. Não existe um 8C obrigatório nesta sequência.

Na etapa 70 reavalie a paridade com Alert, blocos, perfis e um projeto real antes de habilitar propostas de edição. Na 75, 80, 85, 90 e 95 registre quais componentes permaneceram em A, quais foram integrados e como voltar atrás. Preserve um caminho para diagnóstico de incompatibilidade de receitas, perfis e versões. Não generalize as medições de ocorrências diretas para todo o Core.

| Resultado aprovado | Como aplicá-lo aos ciclos 9–15 |
|---|---|
| Manter A em determinada capacidade | Continue com fatos oficiais, teste diferencial contra o compilador e isole decisões específicas que possam divergir. |
| Adotar B | Produza os novos fatos locais durante a compilação, com contexto por unidade, API modular de leitura, erros isolados e comparação com a referência. |
| Adotar C | Além de B quando aplicável, preserve resumos por perfil e geração, dependências reversas e invalidação até estabilizar. Compare com coleta limpa. |
| Resultado parcial ou híbrido | Identifique a implementação por capacidade, preserve o caminho anterior e teste equivalência nas fronteiras. Não mantenha dois caminhos obrigatórios sem razão medida. |

Integre a primeira fatia escolhida na etapa 61 e amplie apenas com testes de paridade. Se a migração exceder o lote, registre o restante como dívida explícita. Uma escolha de linguagem de implementação, remoção de Python, daemon e extensões mutáveis permanecem decisões separadas. Extensões capazes de executar tarefas ou transformar o programa exigem investigação autorizada própria sobre ordem, invalidação, reprodutibilidade e isolamento.

## Critérios transversais para 61–95

1. **Projeto e perfil.** Analise cada configuração suportada com a receita efetiva. Distinga HBP, opções HBM, dependências HBC, Make e PRG individual. Não combine evidências de produtos diferentes. Um executável pode conter bibliotecas sem fonte e dependências resolvidas só em execução.
2. **Atualidade.** Quando o build falhar, diagnostique a falha, conserve a última visão válida como histórica e impeça que sirva de prova corrente. Não introduza parser de recuperação paralelo. Registre edições ainda não compiladas.
3. **Custo total.** Para uma mudança representativa por ciclo meça edição até primeira resposta e consultas repetidas, separando compilação, transporte, persistência, composição, consulta e inicialização. Repita a matriz 8B ao trocar arquitetura e nas etapas 75 e 95. Registre concorrência, tamanho e resultados comparáveis antes de alegar ganho.
4. **Precisão.** Preserve ocorrência, contexto e artefato. Teste cadeias profundas e ciclos. Limites podem restringir esforço ou apresentação. Não podem provar ausência. Quando existirem resumos, compare a resposta composta com controles diretos. Evite expansão de caminhos desnecessária.
5. **Três interfaces.** Para a mesma pergunta publique prompt sem resposta embutida, CLI instalada copiável e fonte Harbour compilável. Mantenha exemplos com resultado esperado, diagnóstico de lacunas e custo. Evolua o cliente de processo antes de congelar uma API. Não exija SQL interno.
6. **Uso real pelo Codex.** Prepare pergunta inédita, configuração e gabarito separado. Sem comandos indicados ao solucionador, registre descoberta, consultas, resposta e confirmação. Sem sessão realmente independente, declare o teste pendente. Não crie subagentes para simular independência.
7. **Pendências herdadas.** Rastreie em DEBT.md cobertura de DO e variádicos, origem de expressões otimizadas, opcodes sem suporte, ligação de callbacks ao produto, custo de reconstrução, transporte concorrente da VM e seleção entre unidades. Cada ciclo atualiza evidência e destino da pendência. Não condicione os demais trabalhos ao fechamento integral.
 
## Como executar

Leia AGENTS.md, experiments/upstream-intelligence/hbci/HBCI-ARCHITECTURE.md, o relatório anterior, seus resultados e a seção autorizada. Para cada ciclo use o SHA aprovado pelo operador. Confira Git e ancestralidade. Trabalhe no checkout atual, em experiment/hbci-<intervalo>-<nome> conforme os títulos abaixo. Use experiments/upstream-intelligence/<intervalo>-<nome> para SPEC.md, PROGRESS.md, DECISIONS.md, REPORT.md, reproduce.sh e evidências compactas. Atualize SPIKE-MAIN.md e inclua-o no primeiro commit com SPEC.md, com a revisão do plano quando aplicável. Preserve alterações alheias, sem reset, clone, worktree ou cópia integral. Artefatos em diretório privado de /tmp, remova apenas os próprios. Registre commits incrementais. Retome uma execução interrompida pelo estado Git e PROGRESS.md.

Implemente, experimente e valide cada etapa. Uma limitação demonstrada é um resultado de pesquisa. Classifique o aceite como completo no recorte, parcial ou bloqueado e continue trabalhos independentes. Nunca simule a dependência de que uma etapa precisa. Pare após a quinta etapa. Publique só o branch autorizado no fork, sem force, release ou instalação permanente. Sem rede, complete o trabalho local e informe o SHA pendente. Nunca inicie outro ciclo por conta própria.

## Regras de evidência

- Compilador oficial, PP, macrocompilador, VM e ferramentas reais de build fornecem os fatos. Sem AST exploratória do fork, gramática paralela, parser de Harbour em Python ou reconstrução textual das decisões da linguagem. Adaptadores podem transportar fatos e consultar grafos. Texto pode localizar candidatos. Ausência de prova nunca autoriza editar.
- Identifique versão, perfil, unidade, geração, origem física e expandida, artefato, sessão e cobertura quando pertinentes. Separe fato estático, relação derivada, candidato, execução observada, premissa confiada, contradição, ausência e limitação da ferramenta. Mostre o primeiro elo faltante e preserve os posteriores.
- Preserve a proposta de Diego. Analisabilidade gradual, tipos explícitos, contratos e fronteiras de confiança são opcionais. Nenhuma inferência de declarações ou assinaturas. Verificar expressões e rastrear valores continua necessário. Sem ativação, preserve fontes, identificadores, PP, diagnósticos, semântica, produtos e compatibilidade. Teste essa propriedade e meça custo. Sintaxe experimental apenas em instrumentação local do compilador oficial após demonstrar a necessidade. Nada de alterações permanentes no compilador distribuído.
- Indexação nunca deve executar a aplicação. Execução só para fixtures sintéticas revisadas, em ambiente autorizado e isolado, sem rede, segredos ou dados reais. Limites de recursos não garantem isolamento. Se faltar isolamento necessário, registre a limitação e siga com análise estática.

## Aceite comum a cada lote

Para cada etapa fixe antes do teste uma pergunta, gabarito independente, controle negativo, perfil e limite da conclusão. Use exemplos reais do Core, contrib, utils ou extras, mais fixtures mínimas para isolar o mecanismo. Reserve ao menos um caso inédito por ciclo. Registre falhas iniciais. Cada item numerado abaixo define o experimento e o resultado exigido. Disponibilize a capacidade pela interface pública quando aplicável, documente o comando e confira a resposta instalada em processo novo.

Ao fechar cada ciclo rode regressão cumulativa e testes novos, separando primeira execução e reaproveitamento. Preserve as 18 receitas, Core 112, RTL 74, PP, semântica, link, VM, HRB, compatibilidade, armazenamento, distribuição, adoção e recuperação. Mantenha denominadores e motivos por perfil. O lote de 74 descritores contrib e o universo anterior de 301 não são intercambiáveis. Compare apenas cargas iguais. Registre p50/p95 com número de amostras suficiente ou publique as amostras, memória, disco e tamanho das respostas. Não invente custos do modelo.

Entregue relatório com cinco linhas de aceite, decisão técnica, limitações, falhas, comandos reproduzíveis, matriz por perfil, mudanças de protocolo e dívida priorizada. Atualize três guias cumulativos com exemplos testados da mesma tarefa por prompt do Codex, CLI e cliente Harbour quando disponível. Registre o que pode ser usado hoje. Informe SHAs local e remoto separadamente na resposta final.

## Ciclo 9 · 61-65-effects

61. Compare argumento por valor e @referência, duas referências ao mesmo destino e escrita indireta. Identifique o que o chamador pode observar. Antes de ampliar operações, audite a origem de cada regra de pilha, referência e atribuição. Diferencie armazenamento certo, possível e desconhecido. Teste passagem adiante por dois PRGs e duas referências ao mesmo destino. Só elimine o valor anterior quando a escrita e o destino forem certos.
62. Teste arrays, hashes e objetos compartilhados. Separe troca de referência de mutação do conteúdo e marque alias desconhecido. Exercite índices computados, conteúdo aninhado e duas alocações no mesmo sítio. Compare cópia explícita com compartilhamento. Um sítio de criação não identifica necessariamente uma instância.
63. Diferencie LOCAL, STATIC, FIELD, MEMVAR, PRIVATE e PUBLIC. Exercite sombreamento, chamada aninhada, alias de banco e restauração da área em fixtures descartáveis. Inclua estado por thread quando disponível, saída antecipada, PRIVATE em função sem parâmetros e área de trabalho alterada por chamada indireta. Use banco sintético descartável.
64. Compare bloco convencional, estendido, aninhado, destacado e macro textual. Preserve o controle 40→45→50, o erro NVALUE e duas instâncias independentes. Compare dois contadores independentes e duas referências ao mesmo contador. Modele criação, passagem, armazenamento e invocação separadamente. Vincule chamada e corpo na mesma sessão ou mostre o elo ausente.
65. Publique efeitos de leitura, escrita, escape e estado externo por caminho. Um provedor desconhecido não pode ser classificado como puro. Teste propagação entre PRGs. Diferencie efeito obrigatório, possível e desconhecido. Reaproveite o resultado 60C ou refaça o controle das duas seleções no mesmo produto se pendente. Trocar só o provedor deve invalidar os efeitos dependentes.

## Ciclo 10 · 66-70-dispatch

66. Identifique criação da classe, declaração e implementação em PP e perfis C53 distintos. Verifique HBGetList_ReadModal e origem composta. Use dois perfis que alterem a origem física conservando a grafia. Registre a cadeia de regras PP e o local de disparo de cada expansão.
67. Separe receptor, seletor, classe provedora, frame e corpo em SELF, SUPER, INLINE e herança múltipla. Preserve o controle MIDDLE:RESULT com corpo de Parent. Teste chamadas aninhadas com mesmo seletor. A identidade reportada no frame não basta para identificar o corpo. Preserve classe e implementação selecionadas.
68. Compare seletor literal, calculado e desconhecido. Verifique 105 candidatos e limites de paginação. Uma execução não elimina os demais candidatos. Acrescente callback via parâmetro e campo de objeto. Compare dois receptores de classes distintas e uma candidata que não executou na sessão.
69. Investigue registro, colisão e descarga de HRB com fontes físicas e virtuais. Diferencie disponibilidade pública e estado interno. Exercite sessões isoladas e rejeite atribuição cruzada. Teste dois módulos com símbolo de mesma grafia e ordem de carga invertida. Associe eventos a sessão e artefato. Se houver concorrência, impeça mistura de threads ou recuse a correlação.
70. Integre despacho e fluxo numa consulta de impacto. Teste substituição de implementação sem mudança de seletor e compare histórico, clientes e perfil reservado. Exija percurso explicável entre ocorrência, receptor, seleção e efeito, com distinção entre estático e observado. Antes de liberar edição, revise cobertura, paridade e custo da arquitetura adotada.

## Ciclo 11 · 71-75-refactor

Revisão aprovada em SPIKE-MAIN.md. Exigir proposta versionada inteira, vínculo físico por declaração e perfil, diff, hashes e revalidação dos bytes e relações. Recusar incerteza com o primeiro elo ausente. Restringir escrita e reversão a fixtures privadas.

71. Gere proposta de rename local por vínculo físico comprovado. Gabarito cColorNorm em Alert, preservando hb_Alert, comentários, strings e homônimos. Confira posições em bytes. Exija que a seleção da declaração não dependa do nome isolado. Compare IDs e vínculos após recompilar. Verifique colunas em bytes antes de aplicar.
72. Detecte colisão de nomes, captura e alteração de escopo. Recuse origens compostas não editáveis e perfis ausentes. Nenhuma substituição global. Inclua variável capturada por bloco e alteração de sombreamento em perfil alternativo. Uma referência dinâmica indeterminada deve impedir recomendação irrestrita.
73. Experimente função STATIC com chamadas e referências. Exija lista de arquivos, hash anterior, alterações previstas e justificativa por ocorrência. Teste arquivo alterado depois da proposta. Inclua uma referência tomada e nunca chamada. Uma proposta deve preservar a referência mesmo quando o grafo de chamadas não apresenta invocação.
74. Exercite .ch compartilhado, regras encadeadas, redefinição e remoção de macros, includes e perfis condicionais. Recuse edição se algum consumidor necessário estiver fora da análise. Introduza uma condição de PP com consumidores divergentes. Separe alteração no disparo da alteração na própria regra. Recuse combinações de perfis incompatíveis.
75. Aplique somente em fixtures descartáveis. Recompile, reindexe, compare relações normalizadas e comportamento observado. Injete falha e verifique reversão byte a byte. Entregue prévia revisável para código real. Compare o custo completo de editar, validar e consultar. Não promova teste de comportamento finito a demonstração geral de equivalência. Entregue um caso aplicável e um recusado.

## Ciclo 12 · 76-80-diagnostics

Reservar apresentação hierárquica e diagnósticos de ambiguidades das propostas, preservando alternativas e o primeiro vínculo ausente.

76. Classifique dependência dinâmica, falta de instrumentação, perfil incompleto e conflito. O diagnóstico deve indicar origem e ação possível. Evite culpar o programa por limitação do analisador. Separe efeito dinâmico genuíno de um opcode ainda não suportado. Use a mesma fonte em dois perfis para distinguir falha de receita.
77. Implemente auditoria externa opcional com IDs estáveis por regra e ocorrência. Verifique mudança apenas de linha e duas ocorrências iguais. Se identificadores de análise mudarem entre gerações, use evidência de correspondência e sinalize ambiguidade. Não aceite por simples contagem.
78. Modele migração incremental. Corrigir uma violação não autoriza introduzir outra. Detecte referência desatualizada, troca de perfil e alterações em CH. Simule mudança de linha, alteração de arquivo incluído e substituição de uma dívida por outra. Registre motivo, alcance e validade de exceções.
79. Experimente níveis desligado, auditoria, aviso e bloqueio para regras selecionadas. Separe falha de política de impossibilidade de certificar. Compare produtos e diagnósticos com a referência. Teste opções independentes por projeto e por perfil. Não use falha da ferramenta para declarar o código inseguro. Não certifique um resultado incompleto.
80. Demonstre migração de um projeto misto sem exigir mudanças no legado desativado. Documente ativação, reversão, exceções e custo. Decida se há evidência suficiente para investigar flag nativo. Demonstre adesão em um módulo com consumidores tradicionais. Registre se um ponto de extensão observado no 8B atende aos diagnósticos sem alterar a linguagem.

## Ciclo 12B · 80a-80e-authority

Base 884e98b2fa134c1094012f6ac0f50d363fd51736. 80A inventário, 80B congelamento, 80C autoridade nativa, 80D retirada operacional, 80E validação diferencial e destino por consumidor. Ver SPEC arquivada. Prevalece a decisão permanente de Diego sobre a continuidade de A. Ao fim de 80E, réplicas herdadas somente em reprodução histórica.

Encerrado com [aceite parcial](experiments/upstream-intelligence/80a-80e-authority/REPORT.md). Preservar consultas diretas, PP e sessões comprovadas. Bloquear expansão dependente de pilha, registro estático de classes, efeitos ou edição até fonte oficial e revisão de Diego. Para a montagem histórica da SPEC, use o lançador do ciclo 12C.

## Ciclo 12C · 80f-80j-native-authority

Base 8d92585d22999081a6802b18de97994b8ffa587b. [SPEC](experiments/upstream-intelligence/80f-80j-native-authority/SPEC.md) de Diego. 80F contratos de evidência, 80G pilha em VM privada, 80H cadeia entre funções, 80I registro de classes, 80J diferencial. Preservar ABI 10 e congelamento. Somente patches privados reversíveis para observar autoridades originais antes e depois de transformações.

Bloqueios de 81–95 até revisão de Diego e fonte compartilhada demonstrada — propagação de confiança por efeitos, verificação de valores e retornos, inferência de caminhos ou garantias de despacho e qualquer edição dependente. Observação de sessão não habilita certificação estática. Nenhum desses lotes está autorizado.

Encerrado em 80J com [aceite parcial e limites por etapa](experiments/upstream-intelligence/80f-80j-native-authority/REPORT.md). Preservar ABI 10. A declaração em -w3 não resolve o registro de GetReadVar. A cadeia gc0 demonstrada em sessão não autoriza propagação estática. Controle vigente com experiments/upstream-intelligence/80f-80j-native-authority/reproduce.sh check. Sem autorização para 81.

## Ciclo 13 · 81-85-trust

Aceite de cada etapa condicionado a revisão do inventário e consumidores, controle de congelamento e proveniência oficial ou fonte única compartilhada. Nenhuma dependência de réplica independente em qualquer linguagem. Expor lacunas e reservar mudanças no Core à revisão de Diego.

Reservar fronteiras de confiança explícitas para provedores, consumidores e receitas das propostas.

81. Prototipe autorização por PRG físico usando manifesto externo. Tente propagação por .ch, macro e cliente. Nenhuma concessão implícita. Garanta que autorização não atravessa includes, macros, nome alternativo do arquivo ou dependência. Escopo inicial por arquivo e por capacidade sempre que justificável.
82. Encapsule acesso dinâmico a campo e criação de HRB. Registre identidade do provedor, assinatura explícita e premissas. Recuse fronteira sem interface suficiente. Associe a promessa ao provedor efetivo e versão. Troque a biblioteca mantendo o nome e exija revalidação. Notifique efeitos externos desconhecidos.
83. Diferencie garantia comprovada, checada em execução e assumida. Valide entrada inválida e declaração falsa deliberada. Rastreie confiança transitiva sem conceder autorização ao cliente. Compare conversão verificada com asserção assumida. Mostre na consulta do consumidor a cadeia de premissas até arquivo e declaração.
84. Teste escape por bloco, @referência, PRIVATE e área de trabalho. Uma declaração de retorno isolada não encerra efeitos desconhecidos. Inclua argumento compartilhado e retorno de bloco que usa estado privado. Diferencie validade da interface e efeito residual desconhecido.
85. Gere inventário de confiança e impacto ao revogar autorização ou mudar implementação. Avalie pragma nativo opcional somente se o manifesto demonstrar limites. Proteja identificadores e PP legados. Revogue uma permissão e mostre os consumidores atingidos. Se houver proposta de pragma, documente sem congelar sintaxe e sem autorizar alteração do compilador distribuído.

Execução autorizada para 81–85 a partir de 7c75c4d0669c0063ebeee2d5756d9b09aa3df0c4.
O [relatório do Ciclo 13](experiments/upstream-intelligence/81-85-trust/REPORT.md)
registra o manifesto externo, resultados por perfil, efeitos residuais e
reversão por desativação ou revogação da política. A ABI 10 continua
operacional com as restrições de 12B e 12C. O protótipo fica no laboratório
externo, sem promoção à distribuição. O encerramento em 85 mantém as
etapas seguintes reservadas.

## Ciclo 14 · 86-90-explicit-types

Aceite de cada etapa condicionado a revisão do inventário e consumidores, controle de congelamento e proveniência oficial ou fonte única compartilhada. Nenhuma dependência de réplica independente em qualquer linguagem. Expor lacunas e reservar mudanças no Core à revisão de Diego.

Reservar tipos explícitos opcionais de Diego, sem inferir assinaturas.

86. Inventarie mecanismos existentes do Harbour, flags e declarações reconhecidas pelo compilador. Construa matriz de comportamento atual antes de propor extensões. Inclua PRGs tradicionais cujos nomes coincidam com sugestões de palavras-chave. Documente o que a implementação oficial já cobre e o que seria extensão.
87. Vincule tipos explicitamente declarados a parâmetros, retornos, locais e membros. Ausência de declaração permanece ausência. Teste homônimos e mudanças de assinatura. Mantenha o modo tradicional como padrão. Sem modo tipado, o corpo ou o valor observado não preenche uma assinatura ausente.
88. Verifique atribuições, expressões, chamadas, NIL, omissões e retornos por ramo conforme regras aprovadas. Onde faltar decisão, documente alternativas sem inventar semântica. Distinga argumentos omitidos e NIL no nível que ainda os preserva. Não deduza omissão a partir de PUSHNIL isolado.
89. Compare conversão explícita verificada e asserção confiada em fronteira autorizada. Teste valor incompatível e uso fora da fronteira. Teste conversão falha, asserção revogada e mudança de biblioteca. Apresente ao cliente a diferença entre fato, verificação executada e confiança.
90. Refaça Main/MyFunc/MyFunc1 com interfaces declaradas. Mude o retorno da folha para string e localize a primeira violação sem reescrever contratos. Compare perfis mistos e execução legada. Exija relatório de paridade desligado e impacto por perfil ligado. Verifique também chamadas em PRGs distintos e origem das violações no PP.

Encerramento experimental em 90. O Harbour oficial já registra declarações
por perfil e verifica em execução o setter tipado demonstrado. A ABI 10
permite associar anotações externas a IDs locais por sítio comprovado.
A matriz identificou lacunas distintas para identidade de interfaces,
verificação de retorno e origem PP completa. Manter anotações externas pendentes quando
faltar identidade oficial. Qualquer integração de novos fatos no Core
fica reservada a revisão de Diego. O Ciclo 15 permanece sem autorização.

## Entrega nativa 1 · E1–E5

Diego autorizou a consulta instalada de tipos explicitamente escritos em
parâmetros formais e LOCAL, com evidência da decisão do compilador em
programas inéditos. A sequência 91–95 fica suspensa. A entrega e os
critérios de aceite estão na [especificação arquivada](experiments/upstream-intelligence/native-declarations/SPEC.md).
A ABI 11 entregou o recorte de declarações locais com consulta instalada.
O [relatório](experiments/upstream-intelligence/native-declarations/REPORT.md)
registra os limites de revisão e as duas suítes históricas parciais.

## Ciclo 15 · 91-95-contracts (suspenso)

Aceite de cada etapa condicionado a revisão do inventário e consumidores, controle de congelamento e proveniência oficial ou fonte única compartilhada. Nenhuma dependência de réplica independente em qualquer linguagem. Expor lacunas e reservar mudanças no Core à revisão de Diego.

Reservar contratos explícitos opcionais de Diego, sem inferir assinaturas.

91. Investigue pré-condições explícitas nos limites de chamada. Teste argumento inválido, efeito colateral e avaliação única. Preserve ordem de avaliação e contagem de chamadas. Isole falha de contrato de erro ordinário do corpo.
92. Modele pós-condições para retorno normal, múltiplos retornos, erro e estado anterior. Diferencie verificação executada e prova estática. Teste retorno antecipado, alteração de argumento e estado anterior compartilhado. Documente as garantias possíveis quando a função interrompe a execução.
93. Experimente invariantes de objeto com construção, mutação, herança e reentrada. Registre momentos válidos de observação e conflitos de substituição. Registre quais obrigações vêm da classe base, quais da derivada e qual corpo foi selecionado. Não imponha regra de herança ambígua sem decisão.
94. Confronte efeitos declarados e observados envolvendo referências, callbacks, banco e código dinâmico. Efeito não visto não equivale a ausência comprovada. Faça a interface mencionar mudanças indiretas e escape. Separe promessa verificada, checada em execução e aceita por confiança em todas as consultas.
95. Faça instalação limpa e validação de ponta a ponta em projeto reservado, legado e opt-in. Entregue matriz por público, custos, riscos, reversão e três guias completos com tarefas equivalentes por Codex, CLI e Harbour. Separe funcionalidades utilizáveis, experimentos e decisões abertas. Pare para revisão. Repita as cargas 8B, compare com a base e indique regressões. Entregue guia para adoção opcional e reversão completa, exemplos autocontidos e primeira tarefa real recomendada. Sem release automática.

## Como autorizar o próximo ciclo

Preencha os campos com a decisão e o SHA verificados. Este modelo não concede autorização por si só.

> Diego autoriza executar o Ciclo [N], etapas [intervalo] do PLANO-HBCI-2.md, sobre [SHA]. Decisão arquitetural aprovada para esta rodada — [decisão e limites]. Leia as regras comuns, a especificação vigente, o relatório e a dívida anterior. Faça a transição histórica, implemente e valide as cinco etapas sem pausa intermediária, no checkout atual e sem subagentes. Faça commits incrementais e publique apenas o branch experimental do ciclo no fork diegopego/harbour-core. Informe SHA remoto, resultados, limitações e decisão pendente. Pare antes do ciclo seguinte.

## Apêndice histórico · escopo original das etapas 46–60

Critérios originais preservados para rastreabilidade. Consulte os relatórios de cada ciclo para saber quais foram demonstrados ou ficaram parciais. Não os execute como novas tarefas.

### Ciclo 6 · 46-50-provenance

Pergunta central — podemos reproduzir uma correlação fonte–VM e detectar quando deixou de ser válida?

46. Reproduza o candidato 0.5.0 antes de mudar a especificação raiz. O reprodutor 41–45 compara SPIKE-MAIN.md com SPEC.md e all abrange sete suítes herdadas. Crie uma entrada cumulativa que valide a especificação de cada ciclo contra sua própria referência versionada e execute também os ensaios 41–45. Demonstre que trocar o documento ativo não quebra o histórico e que adulterar uma especificação é detectado. Não finja preservar uma validação simplesmente removendo-a.

47. Versione os eventos da VM privada com sessão, sequência, identidade de envio, artefato e finalização. Preserve seleção, frame e corpo como fatos distintos. Injete perda, duplicação, reordenação e mistura de sessões em cópias de eventos. Exija diagnóstico e recusa da cadeia completa. Compare com os três envios e três rotas HRB anteriores.

48. Acompanhe posições em blocos embutidos, aninhados e otimizados. Compare emissão e P-code final com slot repetido em duas chamadas da mesma linha. Se uma instrução desaparecer, reporte o último fato válido. Valide posição relativa ao bloco e ao produto.

49. Relacione PRG, .ch, expansão, C gerado e provedor nativo em HBP híbrido e receitas Make. Teste gc0–gc3, C embutido, mudança na ordem de archives e ausência de DWARF. Diferencie seleção no link, origem C demonstrada e execução. Não exija interpretação de P-code em modos sem esse caminho.

50. Exponha percurso por coordenada e ID, com JSON versionado, paginação e diagnóstico de perfil divergente. Demonstre o caso reservado, duas sessões e um índice obsoleto. Separe o teste roteirizado de uma tarefa de descoberta pela CLI instalada, sem fornecer o comando ao solucionador. Se a independência não puder ser demonstrada, declare o limite. Registre migração e reversão.

### Ciclo 7 · 51-55-calls

51. Identifique chamada e função por unidade, escopo, perfil e geração. Separe homônimas STATIC em dois PRGs e nomes públicos iguais.
52. Construa relações diretas e reversas. Compare símbolo externo sem provedor, um provedor e dois em ordens distintas. Só promova a seleção com evidência do build.
53. Cubra referência a função, callback e bloco passado como argumento. Diferencie criação, passagem e invocação efetiva. Inclua referência nunca chamada.
54. Percorra recursão direta, mútua e dependências compartilhadas. Demonstre término, caminho mínimo explicável, paginação sem perdas e truncamento sinalizado.
55. Entregue chamadores e impacto no Core e numa aplicação PRG/CH. Compare antes e depois de mover uma função. Crie cliente mínimo em Harbour consumindo JSON versionado por processo, com argumentos seguros, erros e paginação. Compare IDs com a CLI.

### Ciclo 8 · 56-60-values

56. Associe argumentos posicionais, omitidos, NIL explícito, parâmetros extras e variádicos aos formais segundo eventos oficiais. Preserve a diferença entre omissão e valor.
57. Ligue definições a usos em atribuições, ramos, laços e retornos antecipados. Mostre múltiplas origens e escrita que elimina a anterior.
58. Modele resumos por função, retorno e consumidor. Separe duas chamadas com argumentos diferentes, inclusive em recursão limitada. Exiba dependências incompletas.
59. Execute o gabarito Main → MyFunc → MyFunc1 em três PRGs com b, a e x locais explícitos. Confira 1, 2 e 22 na execução. Exija percurso estático argumentado até o consumidor, sem exigir cálculo constante. Repita com x ambíguo e retorno alternativo.
60. Exponha fluxo reverso e direto na CLI e no cliente. Altere só a folha e confira invalidação, histórico e equivalência com coleta limpa. Nenhuma assinatura inferida.



## Segunda entrega nativa · N2.1–N2.5

Diego autorizou a investigação no branch `experiment/hbci-native-rename`,
a partir de `6826173eb5f37b1d2b488783c6fcce369ea38b12`. A
[especificação](experiments/upstream-intelligence/native-rename/SPEC.md)
exige recompilação e correspondência de vínculos para liberar uma prévia.
O bloqueio legado permanece vigente. As etapas 91–95 seguem suspensas.

## Continuação da segunda entrega · B1–B5

Em 740374a9c1f1b4dddeee8478ba2a4fb1c96702f4, compilação bem-sucedida e
contagem de usos deixaram passar perda e troca de vínculos. Diego autorizou
[prévia instalada](experiments/upstream-intelligence/native-rename-b/SPEC.md)
com cobertura anterior à redução, recompilação e falsificação, em
experiment/hbci-native-rename-b. Preservar bloqueios antigos. N3 e 91–95 suspensas.

## Continuação da segunda entrega · C1–C5

Após 174ee0ec66a8e10e4278a88466c7ff88eb87d801 Diego autorizou
[N2C](experiments/upstream-intelligence/native-rename-c/SPEC.md) no branch
experiment/hbci-native-rename-c. Exigir prova pelo PP para expansão
independente e preservar revalidação integral. N3 e 91–95 suspensas.

## Terceira entrega nativa · N3.1–N3.5

Diego autorizou [N3](experiments/upstream-intelligence/native-expressions/SPEC.md)
em experiment/hbci-native-expressions sobre d1e815159084ebfc8a78c35118704c6311ecde83.
Investigar identidade antes da redução, consulta instalada e recuperação
com prova integral. N4 e 91–95 suspensas.

[Entrega N3.5](experiments/upstream-intelligence/native-expressions/REPORT.md)
com consulta instalada por posição e prévia direta na ABI 14. Preservados
25 aceites e recuperados 16 no denominador gc0. Continuam os bloqueios
sem cobertura, inclusive perfis de múltiplas unidades. N4 e 91–95 suspensas.

## Quarta entrega nativa · N4.1–N4.5

[Autorização](experiments/upstream-intelligence/native-call-relations/SPEC.md)
restrita a relações nativas. Mantidos os bloqueios 12B/12C e as suspensões
de N5, contratos e 91–95.

[Resultado N4.5](experiments/upstream-intelligence/native-call-relations/REPORT.md)
com ABI 15 e relações estruturais no recorte STATIC de uma unidade.
Entre unidades permanecem candidatos. A proveniência de valores continua
sem prova. Preservadas 41 prévias e 210 edições. N5, contratos e 91–95
permanecem suspensos.

## S1 · Integridade após N4

Autorização exclusiva no [mandato S1](experiments/upstream-intelligence/s1-integrity/SPEC.md).
[Controle permanente](experiments/upstream-intelligence/hbci/AUTHORITY.md)
e [resultados](experiments/upstream-intelligence/s1-integrity/REPORT.md).
O controle atual não substitui os congelamentos históricos. Manter abertas
a divergência lexical, as falhas de catálogo e a adoção parcial. Continuam
suspensos trust como certificação, despacho incompleto, classes retiradas,
edição automática, N5 e 91–95. Duas provas futuras independentes permanecem
pendentes, seleção por receita, ocorrência, símbolo, membro e produto,
e definições alcançáveis por caminho.

## S2 · Contrato de consulta e integridade

[Mandato](experiments/upstream-intelligence/s2-integrity/SPEC.md) e
[relatório](experiments/upstream-intelligence/s2-integrity/REPORT.md).
Contrato de consulta 2 sobre ABI 15. Consumir somente com a guarda
correspondente e referência de produtor confiável. Preservar a regressão
estrita e o ensaio separado por sítio. A investigação de classes requer
decisão própria. N5, contratos 91–95, edição, seleção de produto, fluxo e
certificação de despacho continuam suspensos.

## Quinta entrega nativa · N5.1–N5.5

Diego autorizou [N5](experiments/upstream-intelligence/native-registration/SPEC.md)
sobre f301eedfa1e9a96dac0bcee823cdf9fb0da31b04. O
[relatório](experiments/upstream-intelligence/native-registration/REPORT.md)
e a [consulta instalada](experiments/upstream-intelligence/hbci/REGISTRATION.md)
documentam a ABI 16. Entrega parcial de navegação da construção à
referência e ao alvo local. Não certificar instalação ou despacho no
Core. Adoção 11/12 e três falhas estritas. Preservar retiradas, edição
suspensa e limites de autoridade. Sem autorização para N6 ou 91–95.

## Sexta entrega nativa · N6.1–N6.5

[Mandato](experiments/upstream-intelligence/native-product-provider/SPEC.md)
sobre 1ebe3f2592262314299e23a47d98fb4572b69ceb e
[resultado](experiments/upstream-intelligence/native-product-provider/REPORT.md).
HBCI 0.16.1 consulta a definição estática selecionada na construção
hbmk2 indicada em Linux x86-64 GNU. Manter separadas origem física,
instalação e execução. Adoção 11/12 e três falhas herdadas. Sem
autorização para N7, edição ou 91–95.

## Sétima entrega nativa · N7.1–N7.5

[Mandato](experiments/upstream-intelligence/native-single-build/SPEC.md)
sobre a7b86aac982651b7418cf58dd97a6413caea2c49.
[Resultado](experiments/upstream-intelligence/native-single-build/REPORT.md)
e [guia](experiments/upstream-intelligence/hbci/SINGLE-BUILD.md).
HBCI 0.16.2, ABI 16. Navegação demonstrada na mesma ligação GNU de
um HBP de PRGs. A emissão no bloco permanece separada da criação da
expressão. Uso parcial no Core, com barreiras para receita mista e
definições múltiplas. Adoção 11/12 e três falhas estritas herdadas.
Preservar as suspensões de fluxo, despacho certificado, edição automática
e contratos. Sem autorização para N8 ou 91–95.

## S3 · Evidência nativa em projeto misto

Diego autorizou [S3.1–S3.5](experiments/upstream-intelligence/s3-native-evidence/SPEC.md)
sobre 3ce0d3c752bbb3dfa94039ce45380ab3e90794b1.
O [relatório](experiments/upstream-intelligence/s3-native-evidence/REPORT.md)
e o [guia](experiments/upstream-intelligence/hbci/NATIVE-EVIDENCE.md)
registram a seleção e origem em hbtest original com HBCI 0.17.0,
ABI 16. Conferir a origem de todas as decisões, inclusive vetos e
dados persistidos. Excluir da certificação leituras de apresentação
humana, mesmo reserializadas. Exigir canais estruturados versionados,
prova por construção, retirada de testemunhas, comparação positiva e
regressão histórica separada. Sem duplicar regras das ferramentas.
Planos legados não participam da prova de link.

A cobertura segue parcial. HBX, pacotes e membros de archive carecem
de evidência própria. Adoção 11/12 e três falhas estritas herdadas.
Preservar a fiscalização de drift, as retiradas de 80E e as suspensões
de fluxo, inferência, despacho e edição. Sem autorização para N8 ou
91–95.

## S4 · Membro fornecedor de biblioteca estática

[Mandato S4.1–S4.5](experiments/upstream-intelligence/s4-archive-evidence/SPEC.md)
sobre 78242395c5f0ec7f0cb2bbe4654cc3c7418ae86b.
[Relatório](experiments/upstream-intelligence/s4-archive-evidence/REPORT.md)
e [guia](experiments/upstream-intelligence/hbci/ARCHIVE-EVIDENCE.md).
HBCI 0.18.0, ABI 16. Com --native-evidence e --archive explícitos,
o produto v4 demonstra o membro fornecedor no link instrumentado
em hbtest e hbpptest originais. Sem --archive manter a prova direta
v3. Em ambos exigir referência externa e recibo por construção.
Manter a revisão dos produtores, consumidores e vetos, controles de
perda e fiscalização do checkout. Sem promover plano, disponibilidade
ou extração a seleção. Origem física de archive, execução e despacho
continuam sem prova. Permanecem as suspensões de fluxo, inferência,
edição, N8 e 91–95. Adoção 11/12 e três falhas estritas herdadas.

## N8 · Fluxo de controle intraprocedural

[Mandato N8.1–N8.5](experiments/upstream-intelligence/native-control-flow/SPEC.md)
sobre 895acf3cd18d1798f84ee7a2af1a6dc45fafce42.
[Resultado](experiments/upstream-intelligence/native-control-flow/REPORT.md)
e [consulta instalada](experiments/upstream-intelligence/hbci/FLOW.md).
HBCI 0.19.0 observa propostas do percurso oficial de hbdead em
buffers separados. Usar somente a primeira fase e conferir origem
por aresta e geração. Fluxo normal parcial em hbtest e na RTL,
sem inferir inalcançabilidade, valores ou execução. Conservar ABI 16,
a referência externa, as guardas S2–S4 e a revisão exclusiva do
recibo. A extensão decimal é opcional no transporte v4. Adoção
histórica 11/12 e três falhas estritas herdadas. Nenhuma autorização
para N9, 91–95, inferência, contratos, despacho certificado ou edição.
