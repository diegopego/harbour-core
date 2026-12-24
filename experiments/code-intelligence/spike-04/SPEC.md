# Spike 04 — O Codex encontra evidência correta com menos trabalho?

Execute a preparação e o piloto técnico deste experimento no fork diegopego/harbour-core.
Responda em português. Leia AGENTS.md e as instruções locais. Preserve o modelo e a
configuração da sessão. Trabalhe sem subagentes. A execução independente das sessões
de avaliação é uma etapa posterior coordenada por Diego.

## Preparação autorizada

Confira git status -sb, git log -1 --oneline e remotos. Use a revisão do Spike 03
em experiment/spike-03-review, SHA aad1d7870ff624c81cc281102aa2d38249daba48.
Crie experiment/spike-04-agent-evaluation localmente a partir dessa base ou retome
a branch compatível. Preserve edições locais, inclusive as preparadas para commit.
Isole o trabalho se necessário. Limite alterações a SPIKES.MD, SPIKE-MAIN.md e
experiments/code-intelligence/spike-04/. Salve esta especificação em SPEC.md.
Faça commits locais dos entregáveis autorizados. Não publique nem abra PR.
Use cópias privadas para builds e edições. Não altere o compilador, os experimentos
anteriores, o AGENTS.md ou a configuração global. Não use API paga ou serviço remoto
de processamento de código.

## Pergunta e hipóteses

Leia a revisão REVIEW.md do Spike 03 e consulte query.py, replay.py e review_compact.py.
A variante B é a base. A variante C só entra como controle no caso de chamada composta.
Os 14 casos históricos servem para regressão. As 47 interações publicadas mediram
compactação em lote com acesso a respostas futuras. Investigue o uso interativo.

Registre em EXPERIMENTS.md antes dos testes o que falsificaria cada hipótese.
H1. Apresentar respostas curtas ao agente, com detalhes recuperáveis, reduz o texto
necessário para decidir corretamente, inclusive o custo das consultas complementares.
H2. Em tarefas entre módulos e perfis, a API evita buscas sem esconder incerteza.
H3. Em consultas textuais simples, uma busca direta pode continuar mais econômica.

## Etapa 1 — Interface mínima para consumo no shell

Reutilize o cliente B do Spike 03. Forneça um comando local autocontido para o Codex
consultar projetos HBP suportados por nome ou posição, listar referências e simular
uma edição. Pode empregar o próprio JSONL com um adaptador de apresentação.
Documente como o Codex realmente o invoca pelo shell, inclusive como reutilizar a
sessão ou reconstruí-la com custo contabilizado. Dispense MCP e serviços de rede.

Compare JSONL integral e uma apresentação compacta incremental. Cada resposta só
pode depender do pedido, do estado atual e do passado da sessão. Prove com um teste
de prefixo que trocar respostas futuras não altera a projeção das anteriores.
Se usar dicionário, contabilize sua transmissão e reabertura. Não obrigue o modelo a
decodificar tabelas manualmente. Um identificador curto deve permitir pedir detalhes
na versão correta. Rejeite referências expiradas e cruzamento entre versões.

Preserve perfil, snapshot, validade, origem física, número de usos e de intervalos,
vínculo confirmado ou candidato, destino, emissão desconhecida, cobertura parcial,
riscos dinâmicos, erros e truncamento. Se omitir algum campo do resumo, verifique que
a decisão continua correta e demonstre a recuperação dos detalhes. Não converta um
candidato correto em vínculo confirmado. Simulações nunca editam o checkout.

Reproduza em ordem cada uma das três sessões publicadas e confira os 47 registros,
incluindo erros e recuperação. Separe bytes de requisição, bytes de transporte, texto
exposto ao Codex e dados omitidos. Registre em separado execução ao vivo e arquivo
normalizado. Compare com os totais normalizados de 41.743 bytes brutos e 28.254 bytes
em lote usando byte_count do Spike 03. Se divergirem, explique antes de concluir.
Teste uma sessão curta e outra com repetição. Inclua inicialização fria e aquecida.
Avalie a perda de informação com testes negativos e um controle com diagnóstico.

## Etapa 2 — Preparar avaliação independente

Entregue seis pares inéditos de tarefas curtas equivalentes em dificuldade, com
pequenos projetos Harbour compiláveis. Inclua localização simples, homônimos por
escopo, CH compartilhado por perfis, expansão múltipla, expressão eliminada e
renomeação pública com consumidor dinâmico. Varie os nomes e a disposição do código.
A variante com chamada composta pode ser um controle adicional separado.
Inclua ao menos uma verificação de aplicabilidade a um HBP existente no fork,
declarando as limitações para manutenção do core em C.

Para cada par, reserve um membro ao fluxo habitual (rg, leitura de fontes e provas
nativas) e o outro ao mesmo fluxo com acesso opcional à API B compacta. Alterne a
atribuição entre pares com uma semente registrada. Use o mesmo orçamento de tempo,
modelo e ambiente. Em cada tarefa peça uma conclusão, evidências de arquivo e linha,
limites da conclusão e, quando pertinente, o impacto de uma mudança. Não dê pistas
sobre a resposta. O uso espontâneo ou a rejeição da ferramenta também é um resultado.

Crie scripts para gerar dois pacotes independentes e autocontidos, cada um com seis
tarefas e um prompt inicial pronto para colar numa sessão nova. Nenhum pacote pode
expor as respostas, o outro conjunto, histórico de commits, relatórios, resultados
ou nomes de casos que denunciem o gabarito. Valide que a ferramenta e os executáveis
necessários realmente funcionam a partir desses ambientes isolados. Preserve o
gabarito e o avaliador fora dos pacotes. Não afirme cegamento se o ambiente do
agente permitir consultar o gabarito. Registre as limitações desse desenho pareado.

Preveja um modo econômico com dois pares e um completo com seis. Crie um avaliador
reproduzível para conferir os fatos estruturados e uma rubrica curta para avaliar
justificativas manualmente. Penalize certeza falsa, confusão de escopo e omissão de
riscos. Execute testes com respostas certas e respostas deliberadamente erradas.
Uma lista de ocorrências por si só não prova a resolução de um símbolo.

## Etapa 3 — Execução, resultado e transferência

Execute agora o piloto técnico, o replay, os testes de prefixo, a validação dos
pacotes e os controles do avaliador. Registre falhas e prossiga nas etapas possíveis.
A sessão que criou o gabarito não deve se apresentar como avaliador cego.
Não inicie sessões externas em nome de Diego.

Entregue README.md com comandos exatos de preparação e execução, REPORT.md com
medições e limites, scripts, fixtures, resultados compactos, gabarito separado,
PROMPT-A.txt, PROMPT-B.txt e PROMPT-AVALIACAO.txt. Os prompts devem indicar onde
salvar respostas e como medir tempo, comandos, leituras e uso real quando disponível.
Identifique modelo e esforço somente quando declarados ou observáveis. Não converta
bytes ou tempo em créditos. Separe correção, trabalho do agente e custo do modelo.

Atualize o índice para indicar o que já foi medido e o que depende das sessões
independentes. Confira o diff, o Git e o isolamento dos pacotes. Ao final informe
os SHAs, os resultados técnicos e os passos exatos para Diego rodar o modo econômico
em duas sessões novas. Não faça push. Não inicie outro spike.