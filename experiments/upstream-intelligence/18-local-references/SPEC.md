# Upstream 18 — Variáveis LOCAL e limites da consulta de referências

## Resultado desejado

Diego quer perguntar ao Codex onde uma variável é declarada e onde é usada enquanto edita o Harbour Core. Estenda o ciclo operacional do 17 a LOCAL de função ou procedimento, conservando parâmetros formais. A pergunta decisiva é se uma lista curta significa poucos usos observados ou falta de cobertura. Torne essa distinção explícita, inclusive quando a declaração é conhecida e a inversa está vazia.

Entregue uma extensão executável, consultável em processo novo e reproduzível. Não construa outro índice desconectado. Leia o contrato, código, testes e relatório do 17. Consulte 09, 11, 12 e 16 apenas onde ajudarem. Os fatos positivos precisam vir de novas execuções do compilador oficial instrumentado. Não use os resultados antigos como entrada da análise.

## Ambiente e preservação

- Português, sem subagentes. Registre modelo, esforço e velocidade como declarados pelo operador. Leia instruções aplicáveis se existirem. Ausência de AGENTS.md não bloqueia. Não crie nem altere esse arquivo.
- Confira remotos e push URLs, status, índice, ignorados e base. No checkout atual, crie experiment/upstream-18-local-references a partir de experiment/upstream-17-live-unit no commit 13419d33652dae8986913f7ae25417697c13a536 do fork diegopego/harbour-core. Retome somente se compatível. Confira proveniência dos fontes contra harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53. Pare em divergência que impeça preservar o trabalho.
- Únicas mudanças versionadas permitidas são SPIKE-MAIN.md da raiz atualizado por Diego e experiments/upstream-intelligence/18-local-references/. Copie a especificação para SPEC.md nessa pasta e confira com cmp. Preserve Core, headers, ferramentas instaladas, spikes anteriores, mudanças locais e staging alheio.
- Use o checkout por referência. Sem clone, cópia da árvore, archive, worktree, laboratório oculto, reset, clean, stash automático ou rebase. Reutilize o 17 por referência onde viável. Para modificações, mantenha deltas auditáveis na pasta do 18 e materialize em /tmp só os arquivos individuais necessários. Não encadeie cópias integrais dos laboratórios. Documente como o delta é aplicado e valide sua base.
- Por rodada use mktemp -d /tmp/hb-up18.XXXXXXXX e limpeza exclusiva dessa área em saída, erro ou sinal, preservando status. Direcione builds, caches, fixtures mutáveis, transportes e bases para lá. Desative bytecode Python. Compare inventários antes/depois incluindo ignorados e staging. Nada de binários, bancos ou caminhos privados publicados. Não execute aplicações do usuário nem instale globalmente.
- O compilador oficial é a autoridade. Sem AST exploratória, duplicação do lexer, do PP, da gramática, de reduções, escopos ou decisões de resolução em qualquer linguagem. Python permitido para automação, transporte, validação, persistência e consultas. Não crie vínculos por nome, proximidade, contagem de tokens ou ordem de emissão. Não faça piloto de modelos, comparação com regex, MCP ou indexação integral.

## 1. Investigar antes de ampliar

Registre uma linha de base executando a interface do 17 sobre um parâmetro e uma LOCAL diretamente escrita no mesmo PRG. Identifique exatamente onde o vínculo deixa de ser observado. Examine a inserção da variável, vida útil de nós e tokens, resolução nativa, geração e otimizações. Documente com arquivo, função e linha os pontos necessários. Reutilize o menor conjunto de ganchos capaz de provar origem e identidade. Não imponha arquitetura nova por antecipação.

Diferencie três elementos ao medir resultados.

- A ocorrência física em um intervalo do fonte de uma revisão.
- A decisão semântica sobre a declaração à qual a ocorrência pertence.
- Os eventos de emissão, que podem repetir, combinar ou omitir operações.

Uma mesma ocorrência física pode levar a vários eventos. Preserve a evidência e não infle a contagem de ocorrências. Se não houver prova de origem única ou papel, abstenha-se no nível apropriado. Não descarte um vínculo comprovado só porque o acesso é indeterminado.

## 2. Implementação mínima integrada

- Estenda o observador opcional, transporte versionado, validador, SQLite e CLI do ciclo do 17. Declare compatibilidade ou rejeite formatos anteriores com diagnóstico. Preserve a mesma identidade entre declaração, uso e consulta inversa na geração. Separe proprietário, categoria PARAMETER ou LOCAL, unidade, perfil, geração, documento e revisão. Não atribua estabilidade de ID entre gerações.
- Recorte obrigatório de vínculos positivos em funções ou procedimentos com parâmetros formais e LOCAL simples explícita, com e sem inicializador, incluindo lista de declarações em uma linha, leitura e atribuição simples. Trate a inicialização separadamente da declaração quando houver prova. Identifique a categoria por evento nativo. Demonstre que dois identificadores em lados distintos da mesma atribuição mantêm posições e papéis individuais.
- Preserve a API de consulta por posição e inversa por identidade, revalidação de documentos, tentativas negativas de include, perfis, atualizações atômicas, proteção contra ticket antigo e histórico explícito. Conserve linhas e colunas em bytes base 1 e intervalos absolutos semiabertos base 0. Permita consultar um PRG adicional suportado sem editar a ferramenta.
- Apresente em JSON compacto a atualidade da geração, estado do vínculo, declaração e proprietário, usos observados com posições e acesso, quantidade de ocorrências distintas, grau de cobertura e motivos conhecidos de lacunas. Diferencie vínculo desconhecido, acesso desconhecido e inversa parcial. Uma lista vazia nunca autoriza concluir que uma variável está sem uso. Caso o observador não consiga detectar todas as omissões, indique cobertura parcial por padrão mesmo quando nenhum motivo específico foi observado. Não prometa exaustividade, segurança de renomeação ou ausência global.
- Para acesso por referência, separe passagem de endereço de uma alteração efetiva pelo chamado. Não classifique escrita apenas por encontrar @. Para uma operação composta, exija prova para RW. Preserve ambiguidade se aplicável. Nunca transfira referência de bloco a um homônimo externo sem prova.
- Exponha motivos de abstenção observáveis com detalhe opcional. Se uma limitação só puder ser afirmada para a unidade ou categoria, diga isso em vez de atribuí-la a uma variável específica. Não invente detectores com análise textual paralela.

## 3. Aceitação

Defina gabaritos manuais antes de inspecionar o resultado instrumentado dos casos escolhidos. Versione coordenadas, papéis esperados, justificativa, perfil e limites no material de testes. Mantenha nomes, listas de fixtures e expectativas fora do observador e da consulta. Compare com o fonte original dos casos. Não use a própria saída para gerar o gabarito. Para cada caso separe exigências positivas de controles de abstenção.

| Controle | Evidência requerida |
| --- | --- |
| Dois PRGs reais do Core | Selecione LOCAL com leitura e escrita explícitas. Cubra dois proprietários. Reserve um dos PRGs para depois de estabilizar a implementação. Mostre ida e inversa em outro processo, sem ajuste específico. Registre a receita direta como tal. |
| Identidade | Fixture com parâmetro em uma função e LOCAL homônima em outra, variação de caixa, várias declarações na linha e uma LOCAL sem uso explícito. Nenhuma fusão. |
| Inicialização e atribuição | Demonstre LOCAL inicializada, leitura de outra variável no inicializador e x := f( x ). Distinga declaração, inicialização e usos posteriores sem contagem dupla. |
| Limites | Exercite incremento ou atribuição composta, @ por referência, captura em codeblock, parâmetro de bloco homônimo quando aceito pelo compilador e expansão de CH. Para cada caso, prove o vínculo ou documente a abstenção segura. Não amplie o escopo para resolver todos esses mecanismos. Se o compilador rejeitar uma construção, registre o diagnóstico e use um controle válido adicional. |
| Edição | Em fixture temporária desloque a declaração e acrescente um uso. A consulta atual se abstém antes da atualização. Após atualizar, confira a nova inversa e a antiga explicitamente histórica. Um ID anterior nunca resolve silenciosamente para a nova geração. |
| Troca de vínculo | Em duas revisões válidas de fixture mantenha o mesmo uso físico em posição idêntica e mude o vínculo de parâmetro para LOCAL ou vice-versa. Comprove nova categoria, declaração e identidade, preservando histórico. |
| Perfis e paridade | Compare oficial, instrumentado desligado e ligado sob cada receita de teste representativa, incluindo -gc0 e -gc3 e um erro de sintaxe. Status, diagnósticos e produtos públicos devem coincidir dentro da mesma receita. Não normalize divergências silenciosamente. |
| Regressão integrada | Exercite com o observador estendido os parâmetros de dirscan.prg e wait.prg, CH prioritário novo, ambiguidade de perfis, erro/truncamento, transação interrompida e coleta atrasada. Reaproveite asserções do 17. Rodar o 17 intacto separadamente não valida o 18. |
| Repetibilidade | Duas rodadas limpas, projeção lógica determinística, integridade SQLite e chaves estrangeiras, preservação de checkout e staging. |

Registre falsos vínculos, usos esperados mas ausentes, acessos incorretos, duplicações e abstenções por caso. Dê denominador explícito para qualquer medida de cobertura. Separe o conjunto obrigatório dos controles de fronteira. Não extrapole os dados para todo o Core. Se o caso reservado revelar erro, preserve o resultado inicial, corrija a causa geral, repita e identifique outro caso ainda não usado quando viável.

Qualquer vínculo positivo comprovadamente errado ou resposta histórica devolvida como atual impede aprovação integral. Uma abstenção no recorte obrigatório é uma lacuna, mesmo sendo segura. Corrija o que puder no escopo, repita os testes e reporte pendências reais. Não substitua um caso difícil por outro mais fácil sem registrar o original.

## 4. Entrega

Entregue SPEC.md, README.md, REPORT.md, delta de contrato, código e patches, fixtures, gabaritos, testes, reproduce.sh e evidências compactas auditáveis. Inclua instruções copiáveis para preparar uma área temporária, consultar uma LOCAL real, seguir a inversa, observar a edição, atualizar e limpar. O reprodutor padrão deve limpar automaticamente. Registre tempos de coleta, ingestão e consulta, tamanho da resposta e limites da amostra. Mostre uma resposta correta e uma abstenção exatamente como o Codex as receberia.

Conclua com o que o Codex pode afirmar com segurança ao usar a interface e qual a limitação mais relevante encontrada. Não inicie a etapa seguinte.

Na raiz confira a especificação, revise arquivos novos e execute:

    cmp SPIKE-MAIN.md experiments/upstream-intelligence/18-local-references/SPEC.md
    git add -- SPIKE-MAIN.md experiments/upstream-intelligence/18-local-references/
    git diff --cached --stat -- SPIKE-MAIN.md experiments/upstream-intelligence/18-local-references/
    git diff --cached --check -- SPIKE-MAIN.md experiments/upstream-intelligence/18-local-references/

Revise o diff completo das entregas e preserve staging alheio. Faça um único commit:

    git commit --only -m "Upstream 18: variáveis LOCAL e cobertura de referências" -- SPIKE-MAIN.md experiments/upstream-intelligence/18-local-references/

Confirme que o diff contra a base contém apenas os caminhos autorizados e que as duas especificações coincidem no commit. Mediante autorização no prompt, publique exclusivamente experiment/upstream-18-local-references por push normal explícito para o fork diegopego/harbour-core. Sem force, tags ou alteração de outros branches. Confirme o SHA remoto e devolva links permanentes do relatório, contrato, resultados, reprodução e testes.
