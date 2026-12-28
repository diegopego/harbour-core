# HBCI · Ciclo 12C · Recuperação com autoridade compartilhada

Ao enviar o prompt de autorização, Diego permite executar exclusivamente 80F–80J sobre diegopego/harbour-core, branch experiment/hbci-80a-80e-authority, SHA 8d92585d22999081a6802b18de97994b8ffa587b. Único destino experiment/hbci-80f-80j-native-authority. Laboratório experiments/upstream-intelligence/80f-80j-native-authority. Sem subagentes. Não iniciar 81. Registrar configuração declarada pelo operador.

## Preparação e alcance

Leia AGENTS.md, PLANO-HBCI-2.md, arquitetura vigente e todo o fechamento de 12B, incluindo regras, controles, dívida, documentação, resultados e scripts. Confirme Git, base e remoto. A substituição local de SPIKE-MAIN.md é intencional. Confirme identidade do arquivo da base com a SPEC arquivada de 12B pelo Git. Crie o branch na base mantendo o arquivo novo ou retome destino compatível. Preserve trabalho alheio. Inclua no primeiro commit SPIKE-MAIN.md e SPEC.md idênticos e atualize o plano ativo com 12C e os bloqueios de 81–95. Mantenha o mapa separado como guia. Use o mesmo checkout, produtos em /tmp e nenhum clone. Preserve o histórico e os testes do congelamento. Não altere o gabarito para aceitar uma regressão.

A autorização cobre investigar e testar mudanças nativas modulares em build privado descartável. Use patch versionado no laboratório e materialize somente os arquivos necessários ao ensaio. Nada de alterar permanentemente fontes oficiais, instalar dependências globais, lançar versão ou propor alteração upstream. O build legado deve permanecer inalterado. Uma eventual integração permanente exige decisão posterior de Diego.

## Hipótese e disciplina

Investigar se um único ponto de decisão exercido pelo Core pode fornecer ao HBCI fatos suficientes para recuperar uma capacidade perdida. Prioridade para pilha, chamadas e retornos. O 12B já demonstrou a insuficiência do tamanho de instrução. Não repetir apenas essa comparação. Não reativar réplicas históricas em nenhum caminho de produção. Não autorizar novas réplicas nem tabelas de semântica mantidas à mão em qualquer linguagem. Diferencie evento de execução, decisão do compilador, vínculo no produto e derivação estática. Uma execução concreta não certifica outros caminhos. Só aceite uma fonte compartilhada se a decisão efetiva do Core e o consumidor dependem do mesmo mecanismo. Uma tabela consultada apenas pelo HBCI continua sendo duplicação. Preserve o congelamento e seu controle de consumidores. Se o controle exigir atualização, registre diff e justificativa por ID e prove que continua rejeitando as mutações negativas.

## 80F · Linha de base e contratos de evidência

Reproduza check e current de 12B em prefixo privado. Fixe as lacunas de ABI 10 e a questão GetReadVar sem registro. Confronte o pacote instalado com o código. Gere matriz por capacidade com comandos, evidência, hipótese falsificável, controle negativo e critério de promoção. Investigue no Core oficial os pontos reais de emissão, otimização, execução e registro. Diferencie o contexto da VM, macrocompilador e geração C. Determine se a execução pode realmente compartilhar uma decisão de consumo/produção sem alterar comportamento. Registre limites e custo de acoplamento.

## 80G · Experimento nativo de pilha

Implemente e compile pelo menos uma sonda reversível no caminho oficial. Compare observação direta antes/depois de uma operação com reutilização de representação existente ou extração mínima de uma decisão já tomada pelo Core. Não invente uma representação paralela para acomodar a hipótese. Escolha um caso simples e um com aridade variável. Registre identidade do frame, operação, origem, pilha e continuidade, inclusive em chamadas aninhadas. Não confunda diferença líquida de altura com consumo, produção ou identidade de valores. Teste argumentos omitidos, por valor e referência, retornos, ramo não executado, bloco, erro e operações 76 e 104 conforme aplicável. Mostre o primeiro elo ausente em cada caso. Se a única evidência for dinâmica, exponha-a exclusivamente como observação daquela sessão.

## 80H · Cadeia entre funções

Use uma fixture com locais explicitamente declarados em que Main atribui 1 a b, a recebe MyFunc(b), MyFunc guarda em x o retorno de MyFunc1(p), MyFunc1 retorna p + 1 e Main usa a + 20. Separe PRGs e compare com versão na mesma unidade. Demonstre os valores esperados 1, 2 e 22 por oráculo independente. Exija evidência de cada passagem, escrita e retorno antes de atribuir proveniência. Inclua outra entrada de valor coincidente com origem diferente, dois chamadores, retorno alternativo, referência e alias. Proíba pareamento só por nome, posição temporal ou valor. Preserve incerteza e ausência de prova de caminhos. Sem inferir tipos ou contratos. Se a pilha bloquear, teste as parcelas independentes sem simular as demais.

## 80I · Recuperação independente de classes

Investigue o caso perdido GetReadVar. Busque evidência oficial de declaração, registro ou instalação e diferencie os três. Compare com Child, Middle, Parent, SUPER, INLINE e homônimo sem vínculo. Use projeto real apenas para coleta estática e fixtures isoladas para execução. Não recrie associação por grafia, convenções de macros ou forma presumida de operandos. Tente recuperar a pergunta original via consulta instalada. Conte como recuperada somente se responder ao que foi perguntado com nível equivalente de prova. Um registro observado em fixture diferente não substitui a resposta real. Se a recuperação falhar, identifique o menor ponto oficial de instrumentação necessário.

## 80J · Verificação diferencial e decisão

Compare original, instrumentação desligada e ligada com receitas idênticas. Meça perdas, identidade de artefato e eventos, diagnóstico, comportamento, custo frio e incremental e impacto em produção de C. Teste mudança controlada no único produtor, ausência de eventos, sessão cruzada, versão obsoleta e recusa de cobertura insuficiente. Verifique que o consumidor acompanha a mudança ou recusa sem recodificar a regra. Não promova sondas a padrão. Mantenha APIs explícitas de observação separadas da análise estática. Preserve bloqueio de rename, effects e value-flow sempre que faltar autoridade. Repita o conjunto de adoção de 12B com denominador original, controle de congelamento e regressões históricas pelo lançador compatível. Declare qualquer execução não reproduzida. Entregue matriz por ID do registro, custo e recomendação de integração, revisão ou descarte. Diga exatamente quais partes de 81–85 podem começar sem depender de hipóteses.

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

## Encerramento

Prevalecem o escopo 80F–80J, diretório e branch definidos no início. Use o lançador compatível de 12B para o histórico sem reinstalar as réplicas no produto. Diferencie os testes históricos e da versão final. Documente guia neutro, pergunta reservada e gabarito separado. Inclua os cinco aceites, código experimental, comandos reproduzíveis, falhas, decisões, lacunas, hashes, alterações de protocolo e efeitos sobre usuários. Publique exclusivamente o destino autorizado sem force. Verifique SHA remoto. Pare em 80J.

