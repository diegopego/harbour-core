# HBCI · Ciclo 10 · 66–70

Diego autoriza somente experiment/hbci-66-70-dispatch em diegopego/harbour-core desde experiment/hbci-61-65-effects, 834da80c2e08d129f9dd47c5f8c73c74a8144b4e. Mesmo checkout, sem subagentes, publicação exclusiva sem force. Configuração declarada pelo operador GPT-6.3 Astra, Medium, Standard.

Manter A e instrumentação modular reversível. Separar declaração, registro, implementação e identidade de execução inclusive entre unidades, repetições na mesma linha, callbacks escapados e referências. Investigar colisões HRB, falha, recarga e disponibilidade após descarga. Recusar mistura de sessões, threads, artefatos e perfis. Comparar edição e coleta limpa, histórico, custo e provedor alternativo. Investigar recibo do produto na interface instalada. Entregar matriz crítica de prontidão dos ciclos 6–10, sem editar programas nem iniciar 71. Preservar mapa independente e decisões de Diego.

## Uma referência de planejamento

- Na adoção, este conteúdo substitui PLANO-HBCI-2.md na raiz. Não mantenha dois planos ativos. PLANO-HBCI.md permanece histórico. Conserve o histórico Git e todas as especificações concluídas.
- O registro permanente em experiments/upstream-intelligence/hbci/HBCI-ARCHITECTURE.md guarda princípios e decisões aprovadas. Mantenha nele a autoria de Diego. Hipóteses, alternativas e resultados experimentais ficam em DECISIONS.md. Só registre uma escolha definitiva após a revisão correspondente.
- O SPEC.md de cada ciclo fixa a tarefa aceita. SPIKE-MAIN.md espelha apenas a especificação ativa. Antes de substituí-lo, reproduza o ciclo anterior, fixe seu SPEC no mecanismo histórico por SHA e teste que uma alteração indevida continua sendo recusada.
- Cada PROGRESS.md começa com etapa atual, próximo teste, impedimentos e último commit confirmado. Ao retomar, confira esses dados com Git. Cada REPORT.md termina com o que mudou, riscos transferidos, recomendação de continuidade e impacto nas etapas restantes. Não repita experimentos aprovados salvo regressão ou mudança de premissa.
- Após 8B, anote no primeiro commit autorizado do ciclo seguinte o SHA fechado, a decisão de Diego, alternativas descartadas e evidência que motivaria reconsideração. Repita em revisões posteriores apenas para mudanças reais. Deixe o SHA de fechamento no relatório da sessão ou no commit seguinte, sem autorreferência.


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

## Ciclo 10 · 66-70-dispatch

66. Identifique criação da classe, declaração e implementação em PP e perfis C53 distintos. Verifique HBGetList_ReadModal e origem composta. Use dois perfis que alterem a origem física conservando a grafia. Registre a cadeia de regras PP e o local de disparo de cada expansão.
67. Separe receptor, seletor, classe provedora, frame e corpo em SELF, SUPER, INLINE e herança múltipla. Preserve o controle MIDDLE:RESULT com corpo de Parent. Teste chamadas aninhadas com mesmo seletor. A identidade reportada no frame não basta para identificar o corpo. Preserve classe e implementação selecionadas.
68. Compare seletor literal, calculado e desconhecido. Verifique 105 candidatos e limites de paginação. Uma execução não elimina os demais candidatos. Acrescente callback via parâmetro e campo de objeto. Compare dois receptores de classes distintas e uma candidata que não executou na sessão.
69. Investigue registro, colisão e descarga de HRB com fontes físicas e virtuais. Diferencie disponibilidade pública e estado interno. Exercite sessões isoladas e rejeite atribuição cruzada. Teste dois módulos com símbolo de mesma grafia e ordem de carga invertida. Associe eventos a sessão e artefato. Se houver concorrência, impeça mistura de threads ou recuse a correlação.
70. Integre despacho e fluxo numa consulta de impacto. Teste substituição de implementação sem mudança de seletor e compare histórico, clientes e perfil reservado. Exija percurso explicável entre ocorrência, receptor, seleção e efeito, com distinção entre estático e observado. Antes de liberar edição, revise cobertura, paridade e custo da arquitetura adotada.
