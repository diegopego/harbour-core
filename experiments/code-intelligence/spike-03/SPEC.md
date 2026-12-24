# Spike 03 — Consultas ao compilador Harbour para o Codex

## Decisão a tomar

Qual é a menor intervenção que permite ao Codex localizar uma ocorrência escrita,
identificar seu destino quando houver evidência e prever o efeito de uma edição?
Compare o reaproveitamento dos fatos atuais com uma captura nativa adicional.
Entregue uma interface de consulta executável e uma recomendação por tipo de caso.
O trabalho termina com o experimento e a revisão dos resultados. Não promova o
protótipo a componente permanente do core.

## 1. Ambiente, autorização e arquivos

- Responda em português. Leia o AGENTS.md aplicável. Use uma sessão, sem subagentes.
  Preserve a configuração do cliente. Registre modelo, esforço e velocidade somente
  se declarados pelo operador ou confirmados por telemetria, discriminando a fonte.
- Confira git status -sb, git log -1 --oneline, remotos e instruções locais.
  A base esperada é experiment/spike-02-ast-audit, publicada em abd5f5de3a4404c1d5bb518cf8b24d1404f88d5e.
  Verifique a ancestralidade e registre o SHA real. Aceite avanços compatíveis.
  Se a branch de trabalho já existir, retome após conferir o conteúdo. Preserve
  edições locais e o índice Git de Diego. Isole o trabalho se houver conflito.
- Crie a branch local experiment/spike-03-semantic-queries a partir da base do
  Spike 02. Quando esta especificação vier de SPIKE-03.md na raiz, transfira-a
  integralmente para experiments/code-intelligence/spike-03/SPEC.md, verificando
  a igualdade dos bytes. Se recebida como anexo, grave diretamente no destino.
  Se o destino já existir, compare antes de editar e preserve diferenças locais.
- Atualize SPIKES.MD e SPIKE-MAIN.md conforme a organização vigente. Mantenha o
  histórico dos spikes anteriores. Use a pasta spike-03 para os demais arquivos.
  Registre as hipóteses antes dos experimentos. Faça commits locais coerentes
  apenas dos arquivos autorizados. Não faça push, PR, merge ou rebase.
- Preserve AGENTS.md, doc/ast, fontes e testes anteriores. Use cópias isoladas
  para builds, alterações de fixtures e instrumentação. Guarde o patch ou script
  de instrumentação no spike. Não instale dependências globais, publique código,
  versione caches ou use APIs pagas. Não precisa gerar ZIP.
- Faça a investigação, implemente e execute as provas. Diante de bloqueios,
  continue partes independentes. Não encerre apenas com um plano.

## 2. O que reutilizar

Leia o relatório do Spike 02, especialmente E1, E3–E5, E9–E11, P1 e o handoff.
Confira os casos em audit.py, precall.inc e results/cases.json. Examine conforme
necessário tests/ast/project_symbols.py, disk_index.py, routine_preview.py,
index_session.py, rename_transaction.py, hbp_profile.py e a emissão nativa.
Use o Spike 01 para investigar perfis ou o custo de respostas quando pertinente.
Evite repetir builds ou benchmarks sem uma pergunta nova. Reutilize artefatos
somente após verificar versão, flags, origens e dependências.

A revisão C do Spike 02 foi d91a5b913ce46a6aa37274e9e31f2e374cfb1f02.
Diferencie a revisão dos scripts publicados da revisão dos fontes compilados.
Registre divergências relevantes e os comandos reais. Para avaliar o novo
observador, use como controle o mesmo compilador experimental sem o patch
adicional, com os mesmos inputs, flags, Bison e ambiente. Quando comparar com
o upstream oficial, fixe seu SHA e isole diferenças preexistentes do fork.

### Referência externa de desenho de API

Consulte a seção de API do anúncio oficial do TypeScript 7.1, especialmente
Snapshots e File System APIs. Registre a fonte e o que foi adaptado.

<https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/>

Estude como o cliente consulta o compilador, deriva um snapshot por atualização,
aplica arquivos sobrepostos em memória e acessa o estado anterior. Observe o
escopo dos objetos do checker e o descarte de snapshots. Um ID de programa que
persiste entre versões não demonstra estabilidade dos IDs de símbolos.

Transfira para Harbour as ideias que ajudem o agente. A CLI JSONL abaixo é uma
proposta nossa. Dispense TypeScript, Node, MCP ou um novo parser como dependências
deste teste. O Codex deve conseguir operar o protótipo pelo shell habitual.

## 3. Hipóteses e controles

Antes das medições, crie EXPERIMENTS.md com previsões, casos, oráculo,
critérios de refutação e métricas. Compare as três variantes no mesmo corpus.

| Variante | Implementação | Pergunta |
| --- | --- | --- |
| A | Sessão e índice de projeto atuais, medidos separadamente | Em quais ocorrências divergem e por quê? |
| B | Adaptador que consome somente os dados existentes | Quanto se recupera sem alterar a instrumentação nativa? |
| C | B acrescido do observador mínimo baseado em P1, em cópia isolada | Que evidência nova aparece e com qual custo? |

Faça B primeiro. Em C, rode pelo menos o controle P1 e um caso inédito que
possa distinguir as variantes. Se não houver ganho, registre isso e interrompa
a expansão do patch. Se houver uma lacuna, investigue a primeira fase que perde
a informação e teste uma única extensão mínima. Compare HRB byte a byte,
diagnósticos, eventos originais filtrando apenas os novos e comportamento
observável em programas mínimos. Documente fontes de não determinismo.
Uma implementação que resolve manualmente os nomes dos casos não é admissível.

Para cada consulta, separe o que aparece fisicamente, as ocorrências após o
PP, a classificação sintática, os candidatos ou vínculo demonstrado e a evidência
de emissão. Uma chamada no texto pode desaparecer na compilação. Um único
intervalo de CH pode originar usos distintos. Uma chamada emitida pode nunca
executar. Não conclua eliminação apenas porque uma consulta veio vazia.

## 4. Protótipo mínimo acionável pelo Codex

Crie query.py com biblioteca interna reutilizável e um comando de sessão JSONL.
Prefira a linguagem e os mecanismos já presentes no fork. O comando abaixo deve
funcionar a partir da raiz após o preparo documentado. Forneça também um modo
de reprodução não interativo que use a mesma interface.

~~~bash
python3 -B experiments/code-intelligence/spike-03/query.py --stdio
~~~

Uma requisição e uma resposta por linha, com o mesmo id. Reserve stdout para
JSONL válido, descarregue cada resposta imediatamente e envie logs a stderr.
Forneça erros estruturados por requisição e preserve a sessão após entrada inválida.
Use caminhos relativos à raiz do projeto para as consultas. Restrinja edições
virtuais à cópia privada. Atenda ao seguinte contrato mínimo, com exemplos reais
no README. Nomes de snapshots abaixo são ilustrativos.

~~~json
{"id":1,"op":"open","project":"cases/demo.hbp","profile":"default"}
{"id":2,"op":"resolve","snapshot":"S0","file":"app.prg","line":23,"byteColumn":24}
{"id":3,"op":"references","snapshot":"S0","file":"service.prg","name":"Worker","limit":10}
{"id":4,"op":"update","snapshot":"S0","changes":[{"file":"app.prg","start":466,"end":472,"expected":"Worker","text":"Spare"}]}
{"id":5,"op":"diagnostics","snapshot":"S1"}
{"id":6,"op":"release","snapshot":"S1"}
~~~

- Garanta que os exemplos funcionem com as fixtures entregues. Determine
  posições pelo conteúdo real e substitua IDs ilustrativos pelos IDs devolvidos.
  Os offsets 466 e 472 correspondem ao app.prg do Spike 02. Não os fixe na lógica.
- open identifica projeto, módulos, opções, perfil e versão. Use o HBP real.
  Se uma entrada faltar ou o perfil for desconhecido, informe o limite ou erro.
- resolve usa posição no fonte físico. references aceita declaração ancorada
  por arquivo e nome. Em caso de ambiguidade, retorne candidatos e peça posição.
  Suporte também uma declaração por posição. Diferencie alvos estáticos locais
  de públicos e preserve todas as expansões de um intervalo.
- Use linhas e colunas em bytes a partir de 1. Intervalos de bytes começam em 0
  com fim exclusivo. Explicite encoding. Teste acentos antes do símbolo e CRLF.
- update cria uma versão derivada sem escrever no checkout. Use um overlay em
  memória ou cópia temporária privada. Verifique bytes esperados, limites e
  sobreposição de edições. Aplique o lote integralmente ou rejeite-o.
- Mantenha S0 consultável após criar S1. Uma edição inválida deve produzir
  diagnósticos associados ao candidato sem trocar a versão válida. Permita
  corrigir o candidato ou reaplicar a correção sobre S0. Dados anteriores devem
  ser explicitamente identificados. Rejeite mistura de identificadores de versões.
- release libera recursos da versão, rejeita consultas posteriores a ela e
  preserva as demais. Limite a retenção do protótipo e documente descarte.
- Em referências, informe total conhecido, limite, truncamento e como continuar
  sem duplicações. Retorne um resumo pequeno por padrão e detalhes sob demanda.
- Cada resposta de análise identifica snapshot, perfil, fonte física, papel,
  evidências, destino ou candidatos e limites relevantes. Separe cobertura,
  resolução e emissão. Use desconhecido quando necessário. IDs de nós, slots e
  números de símbolos do compilador valem somente na execução que os criou.
- Uma visão por intervalo físico pode agrupar usos, mas precisa informar a
  multiplicidade e preservar os destinos por módulo, expansão e perfil.
- Diferencie a autorização para editar da capacidade de consultar. O protótipo
  só consulta e simula. Reutilize a transação existente em cópia isolada para E9.
  Não implemente um editor, daemon de rede ou servidor LSP completo.

## 5. Corpus diferencial

Monte uma tabela esperada por ocorrência antes de observar as respostas de B
e C. Baseie o oráculo nos casos, nas regras da linguagem, no PP, nos diagnósticos
e na emissão ou execução quando pertinente. Registre quando a fonte do oráculo
for compartilhada com a implementação. Não classifique a concordância entre dois
consumidores do mesmo evento como confirmação independente.

| Caso | Verificação obrigatória |
| --- | --- |
| E1 e P1 | Worker em IIF constante. Localizar a grafia e investigar o destino e a emissão separadamente. |
| E3 e E11 | Mesmo CH em módulos e perfis distintos, com e sem -DOWN_WORKER. Verificar ausência de vazamento de cache. |
| E4 | TWICE Worker. Distinguir duas ocorrências sem duplicar uma possível edição física. |
| E5 | Alterar um entre dois módulos com erro sintático, consultar S0, corrigir e confrontar com análise limpa. |
| E9 | Chamada direta e nome vindo de fora. Rodar antes, após renomear em cópia e após undo. Testar também o nome novo e um conjunto fechado de consumidores atualizados. |
| E10 | Inserir declaração independente e verificar se mudanças de ID local causam vínculos incorretos. |
| Novo 1 | Função estática local e pública homônima em outro módulo, uma chamada eliminada e outra emitida. |
| Novo 2 | Array ou codeblock descartado com referência a rotina e captura. Verificar slots, avisos e efeito no HRB. |
| Novo 3 | Token montado por regra de PP a partir de múltiplos contribuintes. Verificar se uma edição física seria ambígua. |
| Novo 4 | Alteração de CH transitivo compartilhado, retorno à versão anterior e comparação com reconstrução limpa. |

Confirme a validade dos novos exemplos com o Harbour real. Ajuste a sintaxe se
preciso e registre o ajuste. Acrescente controles negativos para comentário,
string, símbolo homônimo e ramo inativo. Reserve ao menos dois casos inéditos
para executar depois de estabilizar a interface. Registre se o agente já conhecia
as respostas. Os casos devem estar em arquivos reproduzíveis.

Investigue explicitamente o significado de incomplete=True em project_symbols.py,
seus consumidores e os critérios reais de preview. Separe essa trilha da usada
por rename_transaction.py em E9. Mostre o que a normalização do HRB verifica
e qual nome continua observável externamente. Uma ocorrência recuperada por B
deve continuar marcada como candidata quando o vínculo não estiver comprovado.

## 6. Experiência real do agente e custo

Use a interface como cliente no shell. Registre requisições e respostas em
arquivos pequenos e gere um replay verificável. Faça pelo menos estas tarefas
com rg e leituras direcionadas e, separadamente, pelo protótipo.

1. Localizar os usos de Worker e explicar por que o número de usos pode diferir
   do número de intervalos editáveis.
2. Identificar qual declaração um uso no CH alcança em cada perfil e justificar.
3. Simular a troca de Worker por Spare em uma ocorrência, consultar as duas
   versões simultaneamente e explicar o efeito esperado com evidência.
4. Identificar o limite da garantia ao renomear uma função pública chamada por nome.

Compare o tempo até obter evidência suficiente, comandos, bytes retornados ao
cliente, erros e lacunas. Inclua leituras auxiliares necessárias. Distinga
tráfego bruto de conteúdo efetivamente entregue ao modelo. Registre tokens e
créditos apenas se observáveis. Uma sessão conhece resultados anteriores,
portanto trate essa comparação como exploratória e alterne a ordem dos métodos.

Meça preparação, consulta aquecida, atualização incremental e memória separadas.
Use repetições automatizadas proporcionais ao custo. Informe n e mediana.
Compare atualizações com análises limpas, incluindo pelo menos um projeto real
da suíte além dos exemplos mínimos. Evite repetir toda a matriz de escala.
Quantifique por variante ocorrências encontradas, vínculos corretos, errados,
ambíguos e ausentes, com denominadores. Diferencie ausência de prova de erro.
Registre a divergência de perfis, o custo de manutenção e o volume de dados.

## 7. Critérios de decisão

- Prefira B nos casos em que atingir a mesma cobertura comprovada de C.
- Recomende C somente para lacunas reproduzidas em B e resolvidas pelo observador
  sem regressão de HRB, avisos, vínculos anteriores ou efeitos observáveis.
- Um vínculo falso apresentado como certo, mistura de versões ou perfil,
  alteração do checkout ou edição tratada como segura no contraexemplo E9
  impede recomendar aquela variante para refatoração automática.
- Se ambas falharem, preserve o menor contraexemplo e localize a informação
  ausente. Explique que pergunta o próximo experimento precisa responder.
- Decida separadamente a utilidade para consulta pelo Codex, para prévias de
  edição e para integração futura ao core. A validade de uma não garante as outras.

## 8. Entrega

Mantenha na pasta do Spike 03 a especificação, EXPERIMENTS.md, README.md,
REPORT.md, query.py, reproduce.sh, fixtures, testes, patches isolados e resultados
compactos. Inclua um exemplo de sessão com dados reais e um teste de replay.
Reproduza a partir de árvore limpa com os fontes fixados e documente dependências.
Se alguma verificação for inviável, indique o bloqueio preciso e o impacto.

O relatório em português deve abrir com a decisão sobre B e C e indicar o ganho
efetivo para o Codex. Inclua matriz de evidências, exemplos de erro, limites,
custo, diferenças em relação ao TypeScript 7.1 e uma seção de revisão independente
com caminhos e comandos para contestar as conclusões. Identifique o que mudaria
a recomendação. Registre quais tarefas ficaram fora ou sem medição.

Confira diff, arquivos rastreados e integridade do trabalho de Diego. Atualize o
índice e o apontador ativo. Faça commits locais dos entregáveis autorizados.
Informe no chat branch, SHAs, testes, limitações, caminho do relatório e se a
interface ficou utilizável. Aguarde autorização para publicar. Não inicie o Spike 04.
