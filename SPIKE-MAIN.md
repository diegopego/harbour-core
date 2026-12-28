# HBCI · Ciclo 12 · Diagnósticos e adoção gradual

Autorizadas somente as etapas 76–80 em diegopego/harbour-core. Base experiment/hbci-71-75-refactor em 912bb41468b09639ddd5e37c256c18c5c5b605fc. Destino exclusivo experiment/hbci-76-80-diagnostics. Sem subagentes. Registre configuração conforme declaração atual do operador.

## Preparação e limites

Leia AGENTS.md, PLANO-HBCI-2.md (plano ativo), HBCI-ARCHITECTURE.md e REPORT, DEBT, DECISIONS e resultados de 71-75-refactor. Confira o SHA, remoto e estado local. A substituição de SPIKE-MAIN.md é intencional. Compare a versão de HEAD com a SPEC arquivada do 11 antes de prosseguir. Crie o branch a partir do SHA indicado preservando o arquivo novo ou retome o destino se confirmar ancestralidade e progresso. Nunca apague trabalho alheio. No primeiro commit inclua explicitamente SPIKE-MAIN.md e cópia idêntica em experiments/upstream-intelligence/76-80-diagnostics/SPEC.md. Verifique os blobs. Mantenha o plano único, sem reescrever etapas passadas. Consulte o mapa já importado apenas para navegação. Confirme no código e na receita efetiva. Não atualize o mapa neste ciclo.

Manter A e uso seletivo de fatos nativos. O objetivo é dizer ao programador por que uma análise foi limitada e permitir adoção opcional por projeto e perfil. A política experimental é externa. Nenhuma alteração permanente do compilador, da linguagem ou do comportamento padrão. Não iniciar 81, implementar pragmas de confiança, contratos ou inferência de tipos. Não aplicar propostas em programas reais.

## Ciclo 12 · 76-80-diagnostics

Reservar apresentação hierárquica e diagnósticos de ambiguidades das propostas, preservando alternativas e o primeiro vínculo ausente.

76. Classifique dependência dinâmica, falta de instrumentação, perfil incompleto e conflito. O diagnóstico deve indicar origem e ação possível. Evite culpar o programa por limitação do analisador. Separe efeito dinâmico genuíno de um opcode ainda não suportado. Use a mesma fonte em dois perfis para distinguir falha de receita.
77. Implemente auditoria externa opcional com IDs estáveis por regra e ocorrência. Verifique mudança apenas de linha e duas ocorrências iguais. Se identificadores de análise mudarem entre gerações, use evidência de correspondência e sinalize ambiguidade. Não aceite por simples contagem.
78. Modele migração incremental. Corrigir uma violação não autoriza introduzir outra. Detecte referência desatualizada, troca de perfil e alterações em CH. Simule mudança de linha, alteração de arquivo incluído e substituição de uma dívida por outra. Registre motivo, alcance e validade de exceções.
79. Experimente níveis desligado, auditoria, aviso e bloqueio para regras selecionadas. Separe falha de política de impossibilidade de certificar. Compare produtos e diagnósticos com a referência. Teste opções independentes por projeto e por perfil. Não use falha da ferramenta para declarar o código inseguro. Não certifique um resultado incompleto.
80. Demonstre migração de um projeto misto sem exigir mudanças no legado desativado. Documente ativação, reversão, exceções e custo. Decida se há evidência suficiente para investigar flag nativo. Demonstre adesão em um módulo com consumidores tradicionais. Registre se um ponto de extensão observado no 8B atende aos diagnósticos sem alterar a linguagem.


## Complementos de aceite por etapa

- 76. Audite rename.py e dispatch.py antes de definir a taxonomia. Hoje uma recusa pode reunir macro, variável dinâmica e falta de cobertura. Dê códigos distintos quando houver evidência e explicite causas indistinguíveis. Classifique o limite de página, UTF-8 e filtro ASCII de 31 caracteres como restrições da interface experimental. Confira a tabela de opcodes contra a revisão oficial e detecte divergência. Não duplique semântica do compilador. Exiba localização, perfil, regra, causa, evidência, primeiro elo ausente, alternativas e ação recomendada. Mostre tabela e árvore de chamadas aninhadas preservando o JSON, inclusive duas ocorrências na mesma linha sem atribuição arbitrária.
- 77. Separe ID da regra, ocorrência e identidade da execução. Não use linha, texto, mensagem traduzida ou número de geração como chave única. Teste deslocamento, duplicação, remoção, troca de ordem e perfis. Na falta de correspondência única, preserve alternativas e peça revisão. Inclua testes de compatibilidade dos clientes antigos.
- 78. Teste uma linha de base com duas ocorrências, remova uma e introduza outra mantendo a contagem. Detecte a nova. Invalide exceções sem prova de correspondência após mudança de perfil ou include transitivo. Registre autor ou origem quando conhecidos, justificativa, validade e alcance. Não invente autorizações. Cache opcional deve concordar com análise limpa.
- 79. Entregue matriz de desligado, auditoria, aviso e bloqueio com saídas, efeito no build e códigos de retorno documentados. Separe violação comprovada, cobertura insuficiente, configuração inválida e erro da ferramenta. Se a política exigir cobertura, indique quando a certificação está indisponível sem atribuir violação ao programa. Teste coexistência com warnings nativos. Desligado deve preservar o fluxo anterior e não exigir a instalação do HBCI para o build legado.
- 80. Use um projeto real PRG/CH com receita hbmk2 e fixtures controladas. Demonstre ativação seletiva, rollback e custo. Inclua pelo menos uma regra positiva comprovada e uma limitação de cobertura. Reaproveite Alert e ADir, o conflito nTotal entre perfis, a origem compartilhada de APPLY e o caso Child/Super como regressões pertinentes. Não generalize o ensaio de Result. Avalie, sem implementar, onde caberia um flag nativo e o que depende de conhecimento do projeto.

## Critérios transversais para 61–95

1. **Projeto e perfil.** Analise cada configuração suportada com a receita efetiva. Distinga HBP, opções HBM, dependências HBC, Make e PRG individual. Não combine evidências de produtos diferentes. Um executável pode conter bibliotecas sem fonte e dependências resolvidas só em execução.
2. **Atualidade.** Quando o build falhar, diagnostique a falha, conserve a última visão válida como histórica e impeça que sirva de prova corrente. Não introduza parser de recuperação paralelo. Registre edições ainda não compiladas.
3. **Custo total.** Para uma mudança representativa por ciclo meça edição até primeira resposta e consultas repetidas, separando compilação, transporte, persistência, composição, consulta e inicialização. Repita a matriz 8B ao trocar arquitetura e nas etapas 75 e 95. Registre concorrência, tamanho e resultados comparáveis antes de alegar ganho.
4. **Precisão.** Preserve ocorrência, contexto e artefato. Teste cadeias profundas e ciclos. Limites podem restringir esforço ou apresentação. Não podem provar ausência. Quando existirem resumos, compare a resposta composta com controles diretos. Evite expansão de caminhos desnecessária.
5. **Três interfaces.** Para a mesma pergunta publique prompt sem resposta embutida, CLI instalada copiável e fonte Harbour compilável. Mantenha exemplos com resultado esperado, diagnóstico de lacunas e custo. Evolua o cliente de processo antes de congelar uma API. Não exija SQL interno.
6. **Uso real pelo Codex.** Prepare pergunta inédita, configuração e gabarito separado. Sem comandos indicados ao solucionador, registre descoberta, consultas, resposta e confirmação. Sem sessão realmente independente, declare o teste pendente. Não crie subagentes para simular independência.
7. **Pendências herdadas.** Rastreie em DEBT.md cobertura de DO e variádicos, origem de expressões otimizadas, opcodes sem suporte, ligação de callbacks ao produto, custo de reconstrução, transporte concorrente da VM e seleção entre unidades. Cada ciclo atualiza evidência e destino da pendência. Não condicione os demais trabalhos ao fechamento integral.
 
## Como executar

Leia AGENTS.md se existir, experiments/upstream-intelligence/hbci/HBCI-ARCHITECTURE.md, o relatório anterior, seus resultados e a seção autorizada. Para cada ciclo use o SHA aprovado pelo operador. Confira Git e ancestralidade. Trabalhe no checkout atual, em experiment/hbci-<intervalo>-<nome> conforme os títulos abaixo. Use experiments/upstream-intelligence/<intervalo>-<nome> para SPEC.md, PROGRESS.md, DECISIONS.md, REPORT.md, reproduce.sh e evidências compactas. Atualize SPIKE-MAIN.md e inclua-o no primeiro commit com SPEC.md, com a revisão do plano quando aplicável. Preserve alterações alheias, sem reset, clone, worktree ou cópia integral. Artefatos em diretório privado de /tmp, remova apenas os próprios. Registre commits incrementais. Retome uma execução interrompida pelo estado Git e PROGRESS.md.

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



## Entrega

Separe SETUP.md e referência operacional neutra da tarefa DISCOVERY.md e do gabarito DISCOVERY-EXPECTED.md. Não antecipe a resposta nos guias autorizados à sessão independente. Documente uma mesma consulta testada em prompt, CLI e cliente Harbour com exemplos diferentes do desafio reservado. Registre descoberta independente como pendente se não ocorreu.

Entregue testes e dados reproduzíveis, resultado por etapa, compatibilidade, limites e recomendações. Confirme que o primeiro commit inclui os dois arquivos idênticos, publique somente experiment/hbci-76-80-diagnostics sem force, confira o SHA remoto e encerre na etapa 80.

