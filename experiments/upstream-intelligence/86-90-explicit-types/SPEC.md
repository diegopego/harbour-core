# HBCI · Ciclo 14 · Tipos declarados e evidência oficial

Autorizadas exclusivamente 86–90 em diegopego/harbour-core. Base experiment/hbci-81-85-trust em eae30392e3ea338762c4cc3db63134e01978ccf5. Destino exclusivo experiment/hbci-86-90-explicit-types. Laboratório experiments/upstream-intelligence/86-90-explicit-types. Sem subagentes. Registre a configuração declarada no prompt. Não iniciar 91.

## Preparação

Leia AGENTS.md, PLANO-HBCI-2.md, arquitetura, registro e controles de 12B, limites de 80J e relatório, dívida e implementação trust de 81–85. Confira status, remoto e ancestralidade. A substituição de SPIKE-MAIN.md é intencional. Confirme pelo Git que a versão anterior de HEAD está arquivada na SPEC do ciclo 13. Crie o branch na base indicada mantendo o arquivo novo ou retome o destino se compatível. Primeiro commit inclui explicitamente SPIKE-MAIN.md e sua cópia idêntica em SPEC.md, verifique blobs. Preserve alterações alheias e o plano único, registrando nele somente decisões novas. Mapa apenas para navegação.

## Limites de autoridade

Investigue o Harbour existente e declarações explícitas opcionais. Não invente sintaxe, semântica de tipos, palavras reservadas, casts ou subtipagem. Não inferir tipos nem completar assinaturas a partir de nomes, corpo ou execução. Distinguir o que o compilador faz internamente da política externa. Sem modificação de Core, VM, PP, gramática ou ABI 10. Não instalar sondas de 12C, reativar módulos retirados ou criar réplicas de regras em outra linguagem. Preservar congelamento, testar seus controles antes e depois. Use compilador oficial, perfis, receitas e produto identificados. Uma busca textual localiza evidências para revisão e jamais decide o vínculo.

A autorização inclui experimentos externos isolados e reversíveis de metadados explicitamente declarados por operador. Se não houver identidade oficial de destino suficiente, mantenha a anotação pendente. Uma anotação externa não equivale a uma declaração aceita pelo compilador. Um diagnóstico pode ser atribuído ao compilador apenas quando realmente emitido. Preserve separadas as conclusões de cada perfil. Não reivindique verificação estática de fluxo, retorno, efeito ou provedor sem a cadeia oficial. Recusa fundamentada permite prosseguir nos recortes independentes.

## Ciclo 14 · 86-90-explicit-types

Aceite de cada etapa condicionado a revisão do inventário e consumidores, controle de congelamento e proveniência oficial ou fonte única compartilhada. Nenhuma dependência de réplica independente em qualquer linguagem. Expor lacunas e reservar mudanças no Core à revisão de Diego.

Reservar tipos explícitos opcionais de Diego, sem inferir assinaturas.

86. Inventarie mecanismos existentes do Harbour, flags e declarações reconhecidas pelo compilador. Construa matriz de comportamento atual antes de propor extensões. Inclua PRGs tradicionais cujos nomes coincidam com sugestões de palavras-chave. Documente o que a implementação oficial já cobre e o que seria extensão.
87. Vincule tipos explicitamente declarados a parâmetros, retornos, locais e membros. Ausência de declaração permanece ausência. Teste homônimos e mudanças de assinatura. Mantenha o modo tradicional como padrão. Sem modo tipado, o corpo ou o valor observado não preenche uma assinatura ausente.
88. Verifique atribuições, expressões, chamadas, NIL, omissões e retornos por ramo conforme regras aprovadas. Onde faltar decisão, documente alternativas sem inventar semântica. Distinga argumentos omitidos e NIL no nível que ainda os preserva. Não deduza omissão a partir de PUSHNIL isolado.
89. Compare conversão explícita verificada e asserção confiada em fronteira autorizada. Teste valor incompatível e uso fora da fronteira. Teste conversão falha, asserção revogada e mudança de biblioteca. Apresente ao cliente a diferença entre fato, verificação executada e confiança.
90. Refaça Main/MyFunc/MyFunc1 com interfaces declaradas. Mude o retorno da folha para string e localize a primeira violação sem reescrever contratos. Compare perfis mistos e execução legada. Exija relatório de paridade desligado e impacto por perfil ligado. Verifique também chamadas em PRGs distintos e origem das violações no PP.


## Testes e fronteiras de aceite

- 86. Primeiro fixe comandos, fontes, gabaritos independentes e resultados esperados por perfil. Localize as produções oficiais e seus consumidores. Contraste sintaxe aceita, informação registrada, warning, erro e execução. Teste níveis de warning incluindo -w1 e -w3 quando disponíveis, separando promoção de warning a erro. Use projetos reais PRG/CH via hbmk2 e fixtures mínimas. Registre casos negativos, inclusive construções aceitas sem checagem demonstrada.
- 87. Compare a mesma declaração em perfis e o mesmo nome em escopos distintos. Registre unidade, bytes, receita, origem, identificador do produtor e nível de evidência. Diferencie falta de declaração, declaração não observável e identidade ambígua. Invalide anotações diante de troca de assinatura, CH transitivo, produto ou provedor. Não transfira dados de um perfil mais rico para outro.
- 88. Exercite separadamente NIL explícito, ausência de argumento, parâmetro opcional, excesso, referência, expressão e dois ramos. Documente o primeiro ponto em que a evidência acaba. Compare decisão do compilador e resultado em fixtures isoladas sem convertê-los em verificador paralelo. Não trate ausência de warning como prova.
- 89. Controle obrigatório herdado do 85. Compare origem declarada physical-unit com origem de macro ou CH conhecida pelo produtor oficial. O manifesto do 13 recebe origem do chamador. Se ela for contraditória ou indeterminada, recuse promoção de confiança mesmo com granted=true. Sem evidência independente classifique como declarado e não certificado. Separe identidade do arquivo revisado de seleção efetiva no produto. Use troca de biblioteca, revogação e premissa falsa. Não altere os resultados históricos.
- 90. Controle Main com b=1, a=MyFunc(b), uso a+20, MyFunc atribui MyFunc1(p) a x e devolve x, folha devolve p+1. Compare uma unidade e PRGs separados, declaração ausente e presente, versão válida e folha que retorna string sem editar interfaces. Só atribua a primeira violação a uma etapa que a observou, exibindo arquivo, linha, perfil e evidência. Se apenas a operação final falhar, registre aí a falha observada e a lacuna anterior. Não promova 1, 2, 22 a prova estática. Preserve o denominador original de adoção e a lacuna GetReadVar.

## Entrega

Matriz legível por máquina e relatório por caso com classe de evidência, produtor, perfil, saída e limites. Mostre a mesma consulta por CLI, cliente Harbour e prompt. Separe guia neutro, desafio e gabarito. Registre retrabalho, falhas iniciais, custos quando disponíveis e itens que exigiriam autorização futura para instrumentar o Core. Informe quais partes de 91–95 têm base verificável. Não desenhe contratos nesta etapa.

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

Use lançadores históricos compatíveis sem reinstalar réplicas na instalação final. Diferencie resultados históricos e atuais. Não execute aplicações reais. Publique somente o destino autorizado sem force e confirme SHA remoto. Pare em 90.

