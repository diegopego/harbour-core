# HBCI · Ciclo 8B · Experimentos de arquitetura 60A–60E

Diego aprovou esta investigação entre as etapas 60 e 61. Execute as cinco etapas em uma sessão lógica, com retomada por PROGRESS.md. Pare para revisão antes da 61. Preserve a numeração e o conteúdo de PLANO-HBCI-2.md.

## Decisão que o relatório deve permitir

Qual trabalho o Harbour pode fazer durante o build, qual precisa do projeto consolidado e qual vale adiar até a pergunta? Avalie tempo do desenvolvedor, correção, manutenção, compatibilidade e risco de divergência. A hipótese de Diego é que aproveitar as estruturas vivas do compilador, com módulos e API, pode evitar trabalho duplicado e reduzir custo. Permita que os resultados a refutem ou confirmem por carga. Diferencie leitura do fonte, compilação de unidade, percurso de representação interna, iteração até ponto fixo, serialização e processo de SO. Conte cada um separadamente quando observável.

## Base, diretórios e autorização

- Fork diegopego/harbour-core. Base experiment/hbci-56-60-values no commit 37ca197f380ec376ba3cae009e69be593e02efa0. Novo branch experiment/hbci-60a-60e-architecture. Diretório experiments/upstream-intelligence/60a-60e-architecture.
- Leia AGENTS.md, PLANO-HBCI-2.md, hbci/HBCI-ARCHITECTURE.md e registros do Ciclo 8 sob experiments/upstream-intelligence. Aplicam-se as regras comuns do Plano 2. Este adendo define apenas o ciclo intermediário.
- Verifique HEAD, remotos e alterações antes de agir. O arquivo CICLO-8B.md colocado pelo operador na raiz é entrada esperada. Crie o branch no checkout existente a partir do SHA aprovado. Se já iniciado, confirme ancestralidade e retome. Sem reset, stash automático, clone, worktree ou cópia integral. Preserve trabalho alheio. Use áreas privadas em /tmp para builds, bancos, produtos e medições. Limpe apenas artefatos próprios.
- ANTES de trocar SPIKE-MAIN.md, reproduza a base 0.8.0 e preserve uma instalação privada da referência A e sua identidade. Use os modos reais do reproduce.sh da etapa 60. Seu cmp exige a especificação antiga na raiz. Promova 56-60-values ao mecanismo histórico que usa o SHA aprovado. Prove que funciona após a troca e rejeita especificação adulterada em cópia descartável.
- Use este adendo como SPEC.md do ciclo e copie o mesmo conteúdo para SPIKE-MAIN.md. Pode mover CICLO-8B.md recebido para SPEC.md, evitando uma terceira cópia versionada. Inclua SPEC.md e SPIKE-MAIN.md no primeiro commit com o trabalho 60A. Preserve a especificação anterior já versionada no seu diretório. Não altere as instruções do operador.
- Faça commits por etapa. Apenas push normal do novo branch para o fork. Sem release, instalação permanente, alteração de main/master, upstream ou branches anteriores. Se não houver rede, complete trabalho local, tente novamente ao fim, informe a pendência. Diferencie SHA local e remoto.
- Mantenha A utilizável. Isole protótipos e patches reproduzíveis, com construção numa área privada e opção desligada por padrão. Não substitua a arquitetura de produção neste ciclo. Sem AST exploratória, parser paralelo, nova VM, inferência de declarações, nova sintaxe ou sistema de contratos. Preserve a autoria e as decisões de Diego.
- A indexação não executa aplicações. Use apenas builds revisados e execução autorizada de fixtures controladas, conforme Plano 2. Extensões externas arbitrárias, callbacks mutáveis e transformação de código ficam fora da execução. Documente possibilidades futuras.

## Desenho comum

Compare três variantes funcionais e um controle de custo. Não confunda o compilador sem análise com um competidor que responde às consultas.

| Variante | Trabalho realizado |
|---|---|
| Controle | Build oficial com análise desligada. Meça também o protótipo desligado para detectar custo residual ou mudanças de comportamento. |
| A | HBCI 0.8.0 fixado. Build normal, coleta e processamento atuais. Registre se há recompilação para indexar. |
| B | Análise local nativa modular usando estruturas da própria compilação. Exporte o resultado local e mantenha o restante comparável a A. Demonstre contagem de compilações e deixe claro se ainda houver uma segunda coleta. |
| C | Mesmo caminho local de B mais resumos persistentes, composição no build do projeto e invalidação incremental. A consulta apenas refina e apresenta quando possível. |

Implemente um percurso vertical real em B e C. Use no mínimo chamadores de uma STATIC e definições que alcançam uma leitura. Inclua dependência argumento–retorno em MyFunc se houver suporte e investigue sua composição em 60C–D em qualquer caso. Mesmas fontes, flags, perguntas, respostas, paginação e nível de evidência. Quando uma variante não alcançar a mesma cobertura, divulgue a lacuna e compare tempos só no subconjunto equivalente. Separe custo de troca de processo, linguagem, armazenamento e localização da análise. Evite atribuir causalidade a fatores que variaram juntos.

## 60A · Inventário e referência congelada

Mapeie em código e eventos oficiais o caminho PP → compilador → otimização → P-code/C → objeto → link → índice → consulta. Para cada fato registre produtor, consumidor, vida útil, transporte, persistência, perdas e regra de invalidação. Inclua binding, pilha, saltos, referências, retornos e posições físicas. Audite observer.c e value_flow.py quanto a regras reproduzidas. Separe algoritmos gerais de decisões específicas da linguagem.

Fixe antes de medir um manifesto de cargas, gabaritos, casos negativos, critérios de comparação e uma reserva inédita. Use Alert, Overwrite, chamadas repetidas com 10 e 20, programa Main/MyFunc/MyFunc1, perfil CH, aplicação PRG/CH independente e uma carga real do Core. Confirme os nomes no checkout. Preserve o resultado esperado fora das perguntas.

**Aceite** — relatório de autoridade por operação com referências de código, contagem de leituras e compilações observáveis, resultados brutos de A e controle, reprodutor e teste histórico negativo. Identifique quais custos ainda não são separáveis.

## 60B · API nativa de observação e análise local

Implemente API mínima de leitura em C com contexto por compilação, ciclo de vida, versão, propriedade de memória, erros e delimitação dos eventos antes e depois da otimização. Reaproveite ganchos existentes quando adequados. Extraia pelo menos uma relação local enquanto a estrutura oficial estiver disponível. Teste dois consumidores independentes, por exemplo coletor de fatos e contador de eventos. Proíba retenção de ponteiros expirados e mutação do programa pelos consumidores do protótipo. Avalie futura integração Harbour e pontos de transformação apenas no desenho.

**Aceite** — compile e exercite B. Mostre os eventos e uma consulta equivalente a A. Compare produtos e diagnósticos contra o controle com recurso desligado e ligado. Investigue diferenças de bytes sem mascarar diferenças semânticas. Teste compilações repetidas, paralelas quando suportadas, erro seguido de sucesso e isolamento entre contextos. Sem reimplementar o frontend.

## 60C · Sessão de projeto e prova de seleção

Use o hbmk2 real como coordenador experimental. Capture a receita efetiva e a identidade de cada unidade, perfis, defines, includes, flags, toolchain, bibliotecas e ordem de link. Exercite PRG isolado, HBP com HBM e HBC, dois perfis condicionais, incremental e paralelo. Verifique caminho alternativo via Make do Core. Documente o que o coordenador consegue saber e o que exige linker ou runtime. Identifique unidades reaproveitadas sem exigir sua recompilação indevida.

Reabra a lacuna 59 em um produto único. Correlacione Main → MyFunc e MyFunc → MyFunc1 com objetos, slots, relocações, provedores e artefato final do mesmo build. Teste troca de provedor, provedor ausente e mistura de provas incompatíveis. Não some dois replays independentes. A saída 22 é observação separada.

**Aceite** — manifesto real por build e trilha auditável das duas chamadas ou primeiro elo faltante demonstrado. Rejeite evidências de outra configuração. Se o build falhar, preserve o último snapshot válido como histórico e sinalize os dados correntes incompletos.

## 60D · Resumos persistentes e atualização

Implemente C. Persista relações diretas e resumos locais com identidade de função, dependências, perfil, geração, versão das regras e proveniência. Reutilize entre processos. Diferencie mudanças de conteúdo, posição, interface e resumo. Preserve a identidade de cada chamada e não misture consumidores. Para recursão, experimente composição por componentes fortemente conexos e ponto fixo em um domínio finito de dependências. Demonstre término, precisão e perda explícita. Compare uma cadeia maior que oito chamadas, recursão mútua, diamante e destino desconhecido. Não enumere todos os caminhos.

**Aceite** — para cada edição compare com coleta integral limpa em área descartável, incluindo posições, estados e relações normalizadas. Mostre o conjunto invalidado e o reutilizado. Verifique que o resultado de outro perfil continua correto. Teste falha parcial, histórico, reinício e rejeição de cache incompatível. Se a propagação não convergir no orçamento, sinalize a fronteira e preserve os resultados sustentados.

## 60E · Medição e decisão

Execute as mesmas sessões em A, B e C. Separe build sem análise, build com análise, primeira indexação, atualização sem edição e edições isoladas em corpo de PRG, comentário que desloca linhas, CH compartilhado, assinatura, provedor e flag de perfil. Inclua edição sem mudança no resumo e outra com propagação real. Use a mesma sequência de 1, 10 e 100 consultas, repetidas e variadas. Meça também uma edição sem consultas. Não some duas vezes custos já incluídos no build.

Registre ponta a ponta desde a edição até respostas verificadas, tempo até primeira resposta, CPU, memória, disco, bytes transportados, processos, unidades recompiladas, resumos reutilizados e invalidados. Separe frio e quente, registre máquina, paralelismo, caches e interferência. Alterne a ordem das variantes. Use ao menos cinco repetições nas cargas pequenas, publique amostras e mediana, p95 apenas com amostra suficiente. Sem regressões concorrendo com benchmarks. Dimensione a matriz pesada com justificativa explícita. Meça o ponto de equilíbrio por carga quando os dados permitirem.

**Aceite** — matriz de paridade semântica antes de velocidade. Compare também complexidade da API, pontos de acoplamento, risco de drift, manutenção e portabilidade. Recomende manter A, adotar componentes de B/C, combinar estratégias ou investigar mais. Declare que evidência mudaria a decisão. Não promova protótipos automaticamente.

## Encerramento

Entregue SPEC.md, PROGRESS.md, DECISIONS.md, REPORT.md, DEBT.md, reproduce.sh, fontes, patches, testes e JSONs compactos. Preserve regressões cumulativas do Plano 2 incluindo grafo, cliente Harbour e fluxo de valores. Registre explicitamente modos executados, falhas, correções e lacunas. Exemplifique uma mesma tarefa por prompt, CLI e cliente Harbour no que estiver disponível.

Na resposta final apresente cinco estados de aceite, desempenho por cenário, conclusão sobre o custo de uma aquisição integrada, resultado dos três PRGs, limites e decisão recomendada para o Ciclo 9. Informe configuração como declaração do operador quando aplicável. Pare antes da etapa 61.
