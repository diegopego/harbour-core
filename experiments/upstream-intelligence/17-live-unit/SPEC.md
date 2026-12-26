# Upstream 17 — Do PRG editado à consulta atualizada

## Objetivo

Provar o primeiro ciclo de uso do índice pelo Codex em código vivo. A partir de uma invocação real e reproduzível do compilador Harbour, localizar uma ocorrência física, consultar sua declaração e as referências dessa declaração, editar a entrada, detectar a divergência, recompilar, publicar uma nova geração atômica e consultar novamente em outro processo. Uma resposta histórica jamais pode parecer atual. Escolha o menor recorte que demonstre isso de ponta a ponta.

Leia o REPORT.md, ARCHITECTURE.md, CONTRACT.md, BASE.md e os testes do 16, consultando os spikes anteriores necessários. Preserve as distinções demonstradas ali. Este é um experimento de integração, sem implementação de produção, indexação global, piloto comparativo, servidor MCP, integração de editor ou novo estudo de ferramentas.

## 1. Ambiente e limites

- Trabalhe em português, sem subagentes, no checkout existente. Verifique instruções aplicáveis se presentes, estado do Git, alterações staged e locais, ignorados, remotos e destinos de push. A ausência de AGENTS.md não bloqueia a execução. Registre modelo, esforço e velocidade como declarados pelo operador.
- Base obrigatória be24a73d1b59f364caae4abcf097731d12cb6d20 do branch experiment/upstream-16-architecture-index no fork diegopego/harbour-core. Confira o SHA remoto, relação com harbour/core em 4b1fbdf964b8520ccd3a03d710512e50df682f53 e identidade dos fontes utilizados. Crie experiment/upstream-17-live-unit na base, ou retome somente se compatível. Preserve a atualização da raiz feita por Diego. Em conflito real, preserve os dados e informe o impedimento.
- Únicos caminhos autorizados para mudanças versionadas são SPIKE-MAIN.md e experiments/upstream-intelligence/17-live-unit/. Copie a especificação para SPEC.md nessa pasta e verifique com cmp. Preserve Core, headers, ferramentas instaladas, spikes anteriores, alterações e índice Git alheios. Não crie AGENTS.md.
- Sem clone, worktree, archive, cópia ou exportação da árvore, laboratório oculto, stash automático, reset, clean ou rebase. Use os fontes originais por referência. Para instrumentar, mantenha patch pequeno e verificável na pasta do 17 e materialize somente arquivos individuais indispensáveis modificados em área temporária. Reaproveite receitas anteriores compatíveis. Não execute scripts que copiem a árvore. Não instale globalmente.
- Cada rodada usa mktemp -d /tmp/hb-up17.XXXXXXXX e limpeza segura por trap em saída, falha ou sinal, preservando status. Direcione builds, saídas, bases, caches e fixtures mutáveis para essa área. Desative bytecode Python. Compare antes/depois incluindo ignorados e staging. O reprodutor padrão não modifica o checkout. Nenhum binário ou banco no commit.
- O compilador oficial decide a semântica. Não reutilize a AST exploratória. Não reproduza em Python ou outra linguagem o lexer, PP, gramática, reduções, escopos, regras de resolução, busca de includes ou VM. Automação, transporte, hashing, persistência e consultas estruturadas são permitidos. Não execute programas do usuário. Execute apenas ferramentas necessárias e controles próprios.

## 2. Recorte vertical

1. Identifique uma invocação efetivamente executada para um PRG real do Core fora da amostra do 16. Prefira uma unidade com parâmetro ou LOCAL simples, usos inequívocos e pelo menos um include. Capture a receita observada no limite do processo ou API. Se a execução foi direta, rotule-a como direta e documente o que falta para representar o build oficial. Não invente perfil a partir de um arquivo nem alegue captura de hbmk2 sem tê-la feito.
2. Exercite também uma pequena fixture editável PRG + CH e uma segunda unidade de controle independente. Mantenha nomes, gabaritos, caminhos e coordenadas esperados somente nos testes. O mecanismo deve aceitar outro PRG dentro do recorte, sem editar código, listas de hashes ou adaptadores. Demonstre com uma unidade reservada após fechar o mecanismo.
3. Limite inicial a parâmetros formais e/ou LOCAL de função em posições físicas diretas com vínculo nativo comprovado. Inclua um homônimo de outra função. Preserve distinção entre declaração e uso, proprietário, revisão e perfil. Papéis R/W somente se observados. Informe limites de cobertura e causas de abstenção. Não prometa renomeação segura. Não atribua vínculo por grafia, proximidade, ordem de emissão ou coordenada isolada.
4. Reúna no mesmo processo de compilação os pontos nativos mínimos de origem, declaração, uso e vínculo. Emita um fluxo versionado opcional, com início, identificadores locais à coleta, diagnóstico, contagens, integridade e encerramento verificável. Não junte por heurística IDs de execuções independentes dos spikes anteriores. Evite mudar ABI pública. Explique custo e ciclo de vida das cópias.
5. Use SQLite inicialmente. Reaproveite partes úteis do 16 por referência ou explique o delta de contrato em um esquema mínimo separado. Nada de alimentar a consulta com resultados publicados, listas de fixtures ou gabaritos. As respostas positivas deste spike devem vir de coletas novas.

## 3. Receita, atualidade e gerações

- Distinga unidade lógica, receita, revisão de cada documento, execução e geração. Capture executável e versão, identidade da instrumentação, diretório, argumentos ordenados, opções efetivas relevantes, defines e ordem de includes, regras padrão, entradas lidas e hashes, resultado e diagnósticos. Considere arquivos de resposta e ambiente pertinente. Restrinja a parte reproduzível ao que puder comprovar. Não exporte segredos, ambiente completo ou caminhos privados desnecessários.
- Registre as dependências reais do PP e a evidência necessária para detectar um include novo com precedência maior. Prefira observar tentativas de abertura no mecanismo oficial. Alternativa aceitável é invalidar conservadoramente quando diretórios de busca mudarem ou revalidar pelo próprio compilador. Documente custos e falsos positivos. Nunca simule a resolução nativa. Registre limites de caminhos, links simbólicos e configuração implícita.
- Verifique integridade e atualidade ao importar e ao consultar. Detecte edição entre coleta e promoção, fluxo truncado ou misturado, IDs pendentes, origem incompatível e compilação inválida. Impeça promoção parcial. Se faltar prova, responda explicitamente desconhecido, desatualizado ou inválido. Documente a janela de corrida residual entre sistema de arquivos e banco.
- Publique fatos, dependências e ponteiro ativo da unidade/perfil na mesma transação. Preserve uma geração válida anterior para consulta histórica explícita. Uma coleta antiga que termina por último não pode reativar uma revisão superada. Mantenha isolamento entre perfis e unidades. Prove reabertura em outro processo. A consulta normal precisa verificar o contexto solicitado e não escolher silenciosamente entre perfis ambíguos.
- Registre a modalidade de emissão efetiva. Exercite -gc0 e -gc3 em uma fixture, comparando cada saída ao respectivo compilador de referência sob a mesma receita. Verifique que os contextos permanecem distinguíveis. Não exija igualdade do C entre modos. Documente -gc1 e -gc2 sem ampliar a matriz obrigatória.
- Delimite produtor e fase. A compilação de PRG, o compilador de macros com seu próprio caminho léxico e gramatical, compilação dinâmica de programas, carga de HRB e execução na VM exigem evidências distintas. Não infira execução a partir do C ou P-code. Não extrapole a captura de LOCAL de bloco comum para macroblocks. C embutido, assembler, despacho dinâmico e escopos avançados de PP ficam fora do recorte semântico. Registre cobertura parcial quando pertinente. Não instrumente a VM nesta etapa.

## 4. Interface para uso pelo Codex

Forneça comandos copiáveis para preparar o observador, coletar/importar uma unidade, consultar por arquivo e posição, obter referências inversas por identidade, verificar atualidade, atualizar e consultar uma geração histórica. Aceite área de trabalho temporária explícita e reutilizável entre processos. Inclua um exemplo completo de sessão com criação e limpeza da área. Evite exigir que o operador descubra IDs internos manualmente.

Resposta padrão curta e estruturada, com arquivo, linha e coluna em bytes base 1, intervalo, declaração, proprietário, referências ou contagem, perfil, geração, estado de atualidade, cobertura e motivo de abstenção. Detalhamento e proveniência sob demanda. Não leia o fluxo completo em cada consulta. Meça separadamente revalidação, acesso ao banco e tamanho da resposta. Sem alegações de ausência global quando a cobertura for parcial.

## 5. Testes de aceitação

Registre para cada controle a entrada, o resultado esperado independente, o observado e a evidência. Classifique passou, falhou ou não demonstrado. Não mascare falha com um resultado histórico.

| Controle | Evidência exigida |
| --- | --- |
| PRG real e unidade reservada | Declaração a partir de um uso e inversa correta em processo novo, homônimo excluído, sem adaptador por arquivo. |
| Edição do PRG temporário | Adicione ou remova um uso e desloque linhas. Antes da recompilação a resposta atual se abstém. Depois, coordenadas e conjunto de referências mudam e a consulta histórica conserva a versão anterior. |
| Edição de CH | Mude um ramo ativo com efeito observável no PRG. Recompile e confira os vínculos. Verifique que a unidade independente continua válida. |
| Sombreamento de include | Com dois diretórios ordenados, crie no primeiro um CH que só existia no segundo. Deixe o CH antigo intacto. Detecte a mudança antes de servir fatos como atuais e comprove a nova escolha pelo PP oficial. |
| Perfis e emissões | Mesmo PRG com define ou ordem de includes diferente e controle -gc0/-gc3. Teste a seleção explícita e a consulta ambígua. |
| Paridade | Compare compilador oficial sem patch, instrumentado desligado e ligado para a mesma receita. Compare status, diagnósticos e bytes dos produtos públicos em condições equivalentes. Explique divergências sem normalização que esconda defeitos. |
| Falhas | Erro de compilação, transporte truncado e falha de escrita do observador. Não promover. Verificar saídas e diagnósticos do compilador separadamente do status da coleta. |
| Atomicidade | Interrompa o importador após gravar e antes de confirmar. Reabra, verifique integridade e ausência de mistura. Recupere com nova coleta válida. |
| Concorrência | Intercale deterministicamente duas unidades e uma coleta antiga que chega atrasada após edição. Comprove isolamento e proteção contra regressão. Declare se houve concorrência real ou apenas intercalamento. |
| Repetição | Reimportação idempotente e duas rodadas limpas com projeção lógica comparável, sem esconder diferenças semânticas. |

Priorize o ciclo real completo sobre funcionalidades extras. Se um controle falhar, investigue, corrija dentro do recorte e repita. Se permanecer impedido, entregue o que for verificável, delimite exatamente o bloqueio e não declare aprovação integral. Não abra outra linha de investigação.

## 6. Entrega e publicação

Em experiments/upstream-intelligence/17-live-unit/ entregue SPEC.md, README.md, REPORT.md, contrato ou delta documentado, fontes e patch necessários, fixtures, testes, reproduce.sh e resultados compactos auditáveis. Documente ferramentas, versões, base e como reproduzir em ambiente limpo. Inclua uma sessão real de consulta antes e depois da edição, comandos exatos, matriz de aceitação, tempos separados de build, coleta, ingestão, consulta e atualização, contagens e espaço em disco. Diferencie medição de inferência. Não estime desempenho global. Conclua se o ciclo já atende ao Codex no recorte e qual obstáculo resta. Não inicie etapa seguinte.

Confira se a especificação da raiz coincide byte a byte com SPEC.md, revise arquivos novos e execute na raiz:

    git add -- SPIKE-MAIN.md experiments/upstream-intelligence/17-live-unit/
    git diff --cached --stat -- SPIKE-MAIN.md experiments/upstream-intelligence/17-live-unit/
    git diff --cached --check -- SPIKE-MAIN.md experiments/upstream-intelligence/17-live-unit/

Revise o diff completo das entregas. Preserve staging alheio e faça um único commit:

    git commit --only -m "Upstream 17: consulta de PRG real e atualização transacional" -- SPIKE-MAIN.md experiments/upstream-intelligence/17-live-unit/

Confirme caminhos, identidade das duas especificações no commit e preservação do checkout. Mediante autorização no prompt, verifique destino efetivo e publique exclusivamente experiment/upstream-17-live-unit no fork diegopego/harbour-core por push explícito normal, sem force, tags ou alterações de branches anteriores. Pare em divergência. Confirme o SHA remoto e devolva links permanentes para relatório, contrato, testes, resultados e reprodução.
