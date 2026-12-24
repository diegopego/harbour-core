# Upstream 02 — Até onde o pré-processador oficial preserva a origem de cada uso?

Diego solicita executar este experimento completo no mesmo checkout de
diegopego/harbour-core. Responda em português. Use uma sessão, sem subagentes.
Preserve as configurações do cliente. Declare modelo e esforço apenas quando
informados pelo operador ou observados diretamente. Não execute a série AST antiga.

## Pergunta e limite

Dado um uso expandido de uma função, o Codex consegue obter do Harbour oficial
o intervalo físico que o originou, a regra e os outros usos que mudariam com uma
edição? Determine separadamente o que é observável, inferido e desconhecido.
A decisão é se as interfaces oficiais bastam para consulta e prévia de impacto
ou se uma informação específica exigiria um novo ponto de observação nativo.

Teste o upstream intacto. Não desenvolva outra gramática, lexer, resolução de
nomes, pilha de reduções ou emulador de PP. Nada da AST do fork, scripts antigos,
patches no core ou instrumentação do C gerado pelo Bison. Use C para uma pequena
sonda consumidora das APIs oficiais. Python ou shell podem orquestrar processos,
comparar fatos estruturados e bytes e executar testes. Não derive semântica de
expressões regulares. Não crie servidor, índice persistente, LSP ou MCP.

## Git e diretórios

1. Confira status, HEAD, remotos e instruções aplicáveis. Preserve alterações de
   Diego, arquivos não rastreados e índice. A base do laboratório é o commit
   12c0684feba5142c182af6540368af2497f549e2 de experiment/upstream-01-tools.
   O controle científico é harbour/core master no SHA
   4b1fbdf964b8520ccd3a03d710512e50df682f53. Mantenha ambos fixos.
2. Crie experiment/upstream-02-pp-origin localmente do commit do laboratório ou
   retome-a após conferir a base. Use o diretório atual. Sem outro clone ou
   worktree. Evite mudanças de branch se houver colisões e preserve trabalho
   local. Não faça reset destrutivo, clean, stash automático, merge ou rebase.
   Confira que os fontes do controle correspondem aos oficiais. Não altere master.
3. Crie experiments/upstream-intelligence/02-pp-origin/. Copie para SPEC.md o
   conteúdo integral deste arquivo e confira a igualdade. Preserve SPIKE-MAIN.md
   na raiz como entrada local de Diego, fora dos commits. Escreva somente na nova
   pasta e em áreas de build descartáveis. Não altere os resultados do Upstream 01.
4. Leia BASE.md, README.md, REPORT.md, scripts/native.sh e fixtures relevantes
   de 01-tools. Reutilize o build verificado se os hashes, opções e binários
   forem rastreáveis. Caso contrário, use o build.sh existente com diretório de
   controle temporário dentro do checkout. Um export de build descartável é
   permitido. Não crie um segundo projeto permanente. Não instale nada globalmente.

## Etapa A — Ler as interfaces antes de escolher a solução

Comece por include/hbpp.h, src/pp/ppcore.c, src/compiler/ppcomp.c e o consumidor
real de tokens do compilador. Verifique nas fontes a configuração de regras,
defines, includes, callbacks e a ordem das operações. Examine HB_PP_TOKEN,
hb_pp_lexNew, hb_pp_lexGet, hb_pp_tokenGet, hb_pp_fileName, hb_pp_line,
hb_pp_traceFile e as rotinas de cópia, expansão e liberação de tokens.
Esses nomes são pistas para investigação. Confirme as assinaturas e a semântica.
Distinga API exportada, interface interna e estado privado. Registre o que
é posição do leitor, posição da invocação e posição física do token.

Atenção à vida útil dos objetos. hb_pp_tokenGet pode liberar o token anterior.
Copie os dados necessários antes da próxima chamada. Não trate endereço de memória
como ID persistente. Não confunda espaços anteriores ao token com proveniência.
Verifique se outras interfaces oficiais oferecem dados adicionais antes de
concluir que uma relação foi perdida.

Antes dos testes, registre em EXPERIMENTS.md hipóteses, controles, fontes de
evidência e o que refutaria cada hipótese. Compare três vias:
A. Compilador oficial com PPO, PPT, dependências e C emitido.
B. Sonda C externa ligada ao PP oficial, sem acesso a estruturas privadas.
C. Recompilação diferencial após alteração mínima em cópia privada e execução.
C é o controle experimental de impacto. Não atribua a B fatos obtidos só em C.

## Etapa B — Sonda e matriz mínima

Construa e teste a sonda. Publique o fonte, comandos de link e bibliotecas usadas.
Configure os mesmos includes, regras padrão, defines e modo de compatibilidade
do compilador usado como referência. Verifique primeiro a equivalência das
expansões nos casos discriminantes. Explique divergências com o hbpp autônomo.
Se um modo de lexing não fornecer tokens físicos antes da expansão, documente o
limite. Não implemente o que faltar por conta própria.

Registre por unidade e perfil a sequência, tipo, valor e tamanho de cada token
observável, posições disponíveis e sua origem documental. Use dados simples,
determinísticos e locais. Separe coordenadas por byte e por caractere. Identifique
as cópias com ocorrências distintas, sem inventar uma origem quando faltar prova.

Monte casos mínimos próprios e independentes da linha AST. Use a fixture
DOUBLE do Upstream 01 como controle de regressão. Inclua:

1. Chamada direta única e duas chamadas idênticas escritas em posições diferentes.
2. Uma só chamada física duplicada pela regra. Compare com o caso anterior
   produzindo a mesma expressão expandida. Use uma função com contador observável.
3. Dois argumentos iguais em intervalos diferentes. Troque sua ordem ou duplique
   apenas um na expansão. Edite cada intervalo em separado e observe qual saída muda.
4. Um CH compartilhado por dois PRGs e dois perfis. Altere o define que controla
   a regra. Verifique a dependência transitiva e a diferença entre editar o
   argumento no PRG e editar a regra no CH.
5. Expansão aninhada e nome composto por fragmentos, se aceito pelo PP oficial.
   Teste também um identificador introduzido pela própria regra.
6. Duas ocorrências na mesma linha com CRLF, tabulação e UTF-8 antes do alvo.
   Verifique offsets nos bytes originais. Controle negativo em comentário ou string.
7. IIF constante e controle com condição variável. Diferencie saída do PP,
   emissão e execução. Um nome no arquivo C, isoladamente, não prova uma chamada.

Marque previamente os intervalos no gabarito das fixtures e mantenha esse gabarito
fora da sonda. Aplique alterações em posições conhecidas apenas no controle C.
Use identificadores sentinela válidos e distintos, compile, execute e restaure
a cópia. Confira que cada mutação afeta só os usos previstos. Se o programa
mudar de semântica por causa do próprio teste, registre a limitação.

## Etapa C — Tentativa de refutação

Procure o menor par de entradas que produza observações equivalentes para uma
interface, mas exija edições físicas diferentes. Compare A e B separadamente.
Declare quais campos entraram na comparação. Não elimine arquivo, linha, regra
ou coluna para fabricar uma equivalência. Se apenas a sequência expandida
coincidir, restrinja a conclusão a essa sequência. Se PPT ou algum callback
distinguir as entradas, registre exatamente o que ainda falta para localizar a
origem. Diferencie ausência no esquema público de perda interna irreversível.

Inclua um caso concreto do core oficial, por exemplo a expansão de SEEK em
include/std.ch com os perfis aplicáveis. Determine o que o agente já consegue
responder com comandos nativos. Não repita a matriz de ferramentas C do primeiro
spike. Só recorra a Clang ou GDB se houver uma questão nova sobre emissão ou despacho.

## Critérios de decisão e entrega

- Reporte por caso as quantidades físicas, expandidas, emitidas e executadas.
  Use desconhecido quando a medida não estiver disponível. Registre acertos,
  intervalos errados, origens múltiplas e abstenções com denominadores claros.
- Classifique cada relação como exposta diretamente, demonstrada por reexecução,
  hipótese ou desconhecida. Não use igualdade textual para promover um vínculo.
- Se uma API oficial resolver o problema, mostre o menor cliente reutilizável.
  Se restar lacuna, identifique a primeira transformação relevante no código C
  e formule a menor pergunta para o próximo spike. Não implemente hooks agora.
- Produza BASE.md, SPEC.md, EXPERIMENTS.md, README.md, REPORT.md, reproduce.sh,
  sonda, fixtures, verificações e resultados compactos. O relatório deve conter
  uma decisão curta, exemplos reproduzíveis para o Codex, limitações e links de
  fonte com linhas no SHA oficial. Não use tempo ou bytes como créditos estimados.
- Execute a reprodução em controle limpo, verifique os testes e a integridade dos
  fontes. Se bloqueado, avance nas partes possíveis e relate falhas precisamente.
  Faça commits locais somente da pasta 02-pp-origin. Confira o diff e o histórico
  desde 12c0684feba5142c182af6540368af2497f549e2. Exclua caches, caminhos pessoais,
  credenciais, binários e artefatos volumosos da publicação.
- Quando autorizado pelo prompt de Diego, publique apenas a nova branch por push
  normal e explícito, sem tags, para diegopego/harbour-core. Confira o destino
  efetivo e o SHA remoto. Nunca publique em harbour/core, em master ou em outra
  branch. Em caso de conflito, preserve os dois históricos e informe o bloqueio.
- Informe no chat decisão, testes, limites, SHA e links do relatório e evidências.
  Pare ao terminar este spike.
