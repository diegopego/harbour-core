# HBCI · Ciclo 9 · 61–65

Autorização de Diego para experiment/hbci-61-65-effects. Executar somente 61–65, sem subagentes, no checkout atual. Publicar somente este branch no fork sem force. Parar antes de 66. Configuração declarada GPT-6.2 Sol, Medium, Standard.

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
