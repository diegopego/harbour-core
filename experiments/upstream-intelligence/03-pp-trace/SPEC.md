# Upstream 03 — De qual argumento veio cada token expandido?

Execute este spike de ponta a ponta, em português, numa sessão sem subagentes.
A meta é responder à pergunta acima no caso PAIR com a menor observação
nativa possível e medir o que falta para passar da identidade à edição física.
Uma resposta negativa reproduzível é um resultado válido.

## 1. Checkout, limites e limpeza

- Confira git status -sb, git log -1, instruções aplicáveis e destinos Git.
  Use o diretório atual. Baseie a branch local experiment/upstream-03-pp-trace
  em experiment/upstream-02-pp-origin no commit
  94a3b33fa8b83a49e68256604414391f6b1a92fc. Retome a branch se já for compatível.
  Preserve o índice, edições e arquivos locais de Diego. Sem reset, clean,
  stash automático, rebase ou mudanças em master. Não altere os spikes antigos.
- Compare os fontes utilizados com o Harbour oficial
  4b1fbdf964b8520ccd3a03d710512e50df682f53. Verifique hashes e opções dos
  binários e bibliotecas reutilizados. Declare limites de proveniência.
- Use somente experiments/upstream-intelligence/03-pp-trace/ para os arquivos
  permanentes. Copie ali esta especificação como SPEC.md, confira a igualdade
  de bytes e deixe SPIKE-MAIN.md na raiz, fora dos commits.
- Trabalhe a partir dos fontes do checkout. Não use clone, worktree, git archive,
  cópia da árvore completa ou diretório oculto de laboratório. Os scripts de
  reprodução de 01 e 02 exportam a árvore inteira. Não os execute nem os encadeie.
- Crie área privada com mktemp -d /tmp/hb-up03.XXXXXXXX, TMPDIR nela, trap de
  saída e tratamento de sinais que preserve o status. Ou use TemporaryDirectory
  com limpeza equivalente. Guarde ali objetos, executáveis, caches, logs, PPO,
  PPT, C gerado, casos mutáveis e a cópia isolada de um fonte se indispensável.
  Limpe automaticamente apenas a pasta criada nesta execução, inclusive em erro.
  Essas regras também valem para reproduce.sh e seus subprocessos.
- Reutilize ferramentas compatíveis. Na falta delas, compile apenas unidades
  necessárias a partir do checkout, com destinos em /tmp. Verifique o estado
  anterior e posterior inclusive de produtos ignorados. Não instale globalmente.
  Registre qualquer dependência indisponível e prossiga com testes independentes.

## 2. Hipótese e controles

Leia REPORT.md, probe.c, fixtures/pair.ch, pair.prg, intervals.json e a lógica
de comparação de verify.py do Upstream 02. Confirme a revisão de ppcore.c.
Registre em EXPERIMENTS.md antes dos testes as previsões e critérios de refutação.

Distinga três perguntas e entregue uma decisão separada para cada uma.

1. O evento de cópia distingue a ordem dos marcadores a e b com argumentos iguais?
2. É possível seguir cada cópia até o token final entregue por hb_pp_tokenGet?
3. A origem pode ser identificada como arquivo e intervalo físico de bytes,
   inclusive com espaços, tabulação, acentos e CRLF?

Não infira 2 ou 3 do sucesso de 1. O ordinal de um marcador não é uma posição.
Uma cópia pode sofrer outra expansão ou desaparecer antes da saída.

A — Controle oficial. Reuse a sonda pública de 02 sem a trilha nova. Reproduza
PAIR normal e invertido com o mesmo nome de arquivo em diretórios temporários
distintos. Registre igualdades e divergências dos tokens, PPO, PPT e, quando
o compilador estiver disponível, C emitido e execução. Preserve a distinção
entre leitura do CH e observações públicas que não mostram o CH integral.

B — Observação do PP em execução. Investigue primeiro uma forma externa de
observar o caminho nativo com símbolos de depuração e GDB se já for viável.
Não gaste a investigação em configurar esse caminho se faltarem símbolos.
Em alternativa, está autorizada a instrumentação experimental mínima de uma
cópia exclusiva de src/pp/ppcore.c em /tmp para construir uma sonda separada.
Mantenha o checkout intacto. Guarde o pequeno patch ou instrução de construção
na pasta do spike. Não modifique headers públicos, ABI, gramática, parser Bison
ou o compilador instalado. Verifique qual objeto foi ligado por mapa de link
ou evidência equivalente. Evite confundir um objeto oficial com o instrumentado.

C — Oráculo diferencial externo. Em cópias privadas, altere um argumento por
vez em offsets definidos previamente no gabarito. Confira a expansão resultante
e, se disponível, a execução. O observador B não pode receber o gabarito, nomes
de fixture, offsets esperados, saídas de C ou regras especiais para PAIR.

## 3. Experimento mínimo e extensões condicionais

- Inspecione hb_pp_matchResultAdd, hb_pp_matchResultGet, hb_pp_tokenClone,
  hb_pp_patternStuff, hb_pp_patternReplace, hb_pp_tokenGet e liberação de tokens.
  Comece pela cópia de marcadores regulares em ppcore.c, por volta da linha 4265.
  Observe a entrada capturada e a cópia antes de avançar os ponteiros. Registre
  a expansão, marcador, número da ocorrência e relacionamento origem → cópia.
  Se uma única observação não chegar ao token final, demonstre o contraexemplo
  antes de adicionar um segundo ponto de observação.
- Use IDs locais à execução. Ponteiros podem servir de chaves transitórias com
  controle do ciclo de vida. Não os publique como identidade estável. Teste
  chamadas repetidas com liberação e reuso de memória. Trate como desconhecido
  qualquer vínculo sem evidência suficiente.
- Para a terceira pergunta, verifique em que ponto da leitura o deslocamento
  físico fica indisponível. Se necessário e viável, faça uma variante separada
  com a menor observação extra na entrada do PP. Registre o custo incremental.
  Não deduza offsets de espaços, ordinal, busca textual ou alinhamento de strings.
  Se houver normalização de bytes antes da observação, delimite a perda. Não
  fabrique colunas para tokens sintéticos, concatenados ou de origem múltipla.
- Use somente o processamento nativo do Harbour para determinar regras, captura,
  escopo e expansão. Nada da AST ou hooks experimentais do fork. Proibido recriar
  o lexer, gramática, regras, reduções ou resolução da linguagem em Python, C ou
  outro ambiente. Scripts podem operar processos, comparar bytes, ler eventos e
  verificar as relações explicitamente emitidas pelo PP.
- Preserve a sonda pública como canal de controle. Emita a trilha separadamente.
  Compare saídas públicas, arquivo de tokens, PPO, PPT, diagnósticos e códigos
  de saída entre execuções equivalentes com e sem observação. Compare cada
  variante com sua própria entrada. Não alegue paridade do compilador ou HRB
  se a instrumentação só tiver sido ligada ao cliente externo do PP.

## 4. Matriz curta

1. PAIR(Tick(), Tick()) com a,b e b,a. Fixe o mesmo nome do CH. Exija que a
   identidade da cópia acompanhe a origem, inclusive quando os textos coincidirem.
2. DOUBLE com uma origem usada duas vezes e duas chamadas diretas idênticas.
   Preserve a diferença entre quantidade de usos e de intervalos editáveis.
3. Caso inédito com repetições em uma linha e duas invocações consecutivas da
   mesma regra. Troque a ordem de um único par e verifique contaminação entre eles.
4. Um CH compartilhado em duas unidades e dois perfis. Confirme a regra ativa.
5. Caso com CRLF, tabulação e UTF-8 antes da chamada. Confira bytes conhecidos.
6. Uma expansão aninhada e um literal da regra ou concatenação. Use-os como
   controles de limite. Não amplie o patch para resolver toda a linguagem.

Para cada caso separe a verdade do gabarito, os fatos de B e a confirmação de C.
Informe acertos, erros, desconhecidos e relações extras, com denominadores.
Inclua teste negativo com dois destinos de origem trocados artificialmente no
resultado. O avaliador deve detectar a inversão mesmo com valores idênticos.
Meça bytes de eventos e custo de execução em amostra pequena repetida. Separe
inicialização do custo por expansão e registre configuração de debug.

## 5. Entrega e publicação

- Entregue SPEC.md, BASE.md, EXPERIMENTS.md, README.md, REPORT.md, reproduce.sh,
  código mínimo, fixtures novas e results/ compacto. Inclua exemplo legível de
  PAIR e uma tabela por etapa. Documente o comando para reproduzir no checkout.
  Explique quais respostas o Codex pode dar e quais exigem abstenção.
- Repita a prova em nova área vazia de /tmp e faça a limpeza automática.
  Registre resultados observados, falhas, limites e o menor próximo teste.
  Não estime créditos com base em tempo ou volume.
- Confira o diff contra a base, a integridade dos fontes e a ausência de resíduos.
  Faça commits locais exclusivamente da pasta 03-pp-trace. Não inclua segredos,
  caminhos pessoais, binários, caches ou a cópia integral de ppcore.c.
- Se a mensagem de Diego autorizar publicação, confira o destino efetivo e
  publique exclusivamente a nova branch experiment/upstream-03-pp-trace no
  fork diegopego/harbour-core por push normal explícito, sem force ou tags.
  Não altere upstream nem master. Verifique o SHA remoto e forneça links do
  relatório e dos resultados. Se houver divergência, preserve os históricos.
- Encerre ao concluir este experimento. Não inicie o seguinte.
