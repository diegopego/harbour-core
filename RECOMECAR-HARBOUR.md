# Reinício da investigação de ferramentas sobre o Harbour oficial

Diego autoriza executar agora a preparação Git e o primeiro spike desta nova série.
Trabalhe em português, em uma sessão, sem subagentes. Preserve o modelo, o esforço
e a configuração do cliente. Conclua a preparação, os testes, o relatório e os
commits locais. Não pare depois do planejamento. Não publique alterações.

## Objetivo original e mudança de direção

Quero descobrir a maneira mais eficaz e econômica de o Codex investigar,
modificar e validar o Harbour Core oficial. A pergunta é quais ferramentas
disponíveis hoje melhoram o trabalho real do agente sobre a base original.

Os experimentos de AST e os Spikes 01 a 03 pertencem a uma linha exploratória.
Preserve seu código, commits, branches, arquivos locais e resultados. Recomece a
avaliação do zero sobre o upstream. As conclusões anteriores são hipóteses.
Este pedido substitui a execução do antigo Spike 04 de integração da variante B.
Não retome o desenvolvimento da AST nem execute instruções históricas de retomada.

## 0. Identificar o repositório e preservar o trabalho

1. Confira diretório, git rev-parse --show-toplevel, git status -sb, git log -1,
   git worktree list --porcelain, branches locais, remotos e seus destinos.
   Não publique URLs com credenciais. Identifique remotos por proprietário e
   repositório, sem presumir que origin seja o fork ou upstream seja o oficial.
   Fork esperado: diegopego/harbour-core. Oficial: harbour/core.
2. Se não for o fork correto, não altere a árvore errada. Localize o checkout
   correto no workspace autorizado. Se necessário, clone o fork público em
   diretório novo permitido. Nenhuma alteração em configuração global do Git.
3. Registre fora da árvore de trabalho a branch e SHA iniciais, o estado do
   índice, o diff e a lista de arquivos locais relevantes. Preserve os arquivos
   no lugar. Sem reset destrutivo, clean, stash automático, rebase, exclusão de
   branch, remoção de worktree preexistente ou sobrescrita de trabalho local.
   Confira também se há merge, cherry-pick ou rebase em andamento.
4. Localize e registre as pontas disponíveis de experiment/consolidate,
   experiment/spike-01-code-intelligence, experiment/spike-02-ast-audit,
   experiment/spike-03-semantic-queries e experiment/spike-03-review.
   A revisão publicada do terceiro spike é aad1d7870ff624c81cc281102aa2d38249daba48.
   Se HEAD estiver destacado, proteja-o com uma referência local nova antes de
   mudar de branch. Preserve também commits locais ainda sem push.
5. Se esta instrução veio como RECOMECAR-HARBOUR.md na raiz, leia-a integralmente,
   guarde uma cópia privada temporária antes de trocar de branch e mantenha a
   cópia de Diego intacta. Se veio pelo chat, use o texto integral como especificação.

## 1. Voltar à branch principal e estabelecer uma base limpa

A branch principal verificada nos dois repositórios se chama master. “Voltar ao
main” nesta tarefa significa retornar ao código oficial em master. Não crie main.

- Confirme os HEADs remotos via git ls-remote --symref quando possível. Consulte
  especificamente refs/heads/master. Atualize apenas as referências necessárias
  com git fetch sem prune nem force. Se não houver remoto oficial, use diretamente
  https://github.com/harbour/core.git sem substituir os remotos de Diego.
- Fixe o SHA do master oficial em BASE antes de outros fetchs. Confira que o
  objeto está no clone. Referências vistas na preparação deste pedido:
  oficial 4b1fbdf964b8520ccd3a03d710512e50df682f53, fork
  c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64. Aceite avanços verificáveis.
  Se a rede estiver indisponível, pode usar o SHA oficial acima se o objeto
  existir localmente. Nesse caso descreva a base como fixa, sem alegar atualidade.
  Não substitua a base por uma revisão experimental.
- Compare master local, master do fork e BASE com merge-base --is-ancestor e
  rev-list --left-right --count. Registre SHAs antes e depois. Se master local
  não existir, crie-a a partir de master do fork verificada ou de BASE.
- Se a árvore estiver limpa e master livre, execute git switch master. Atualize
  a master local exclusivamente por git merge --ff-only do SHA BASE se a master
  local for ancestral. A presença apenas do arquivo de instrução não rastreado
  é compatível com a troca se ele não colidir com nenhum caminho de destino.
  Se master divergir, contiver commits próprios ou estiver em uso em outro
  worktree, preserve-a e prossiga com o experimento diretamente de BASE.
- Se houver trabalho local, operação em andamento ou risco de colisão, mantenha
  o checkout inicial no lugar e use outro worktree limpo de BASE. Não mova
  edições locais entre branches. Informe no fim qual diretório ficou em master.
- Nenhum push, inclusive de master, mudança da branch padrão remota ou PR.
  A sincronização remota é uma ação separada. Não é necessária para o spike.

## 2. Isolar e organizar o novo laboratório

Use três funções de diretório distintas, preferencialmente worktrees irmãos
dentro das permissões locais. Se o editor restringir escrita ao workspace,
use diretórios privados autorizados ou um clone local independente sem hardlinks.
Mantenha os entregáveis em caminho persistente e acessível ao usuário.

1. Checkout de Diego. Deixe-o em master quando a troca for segura. Em caso de
   restrição a uma única árvore persistente, pode usar o checkout limpo para a
   branch nova depois de passar por master. Informe essa escolha explicitamente.
2. Laboratório. Crie a branch local experiment/upstream-01-tools **do SHA BASE**.
   Use git worktree add -b experiment/upstream-01-tools <diretório-novo> <BASE>
   quando possível. Em retomada, localize o laboratório existente e confira a
   base registrada. Nunca recrie ou sobrescreva uma branch existente. Se houver
   colisão incompatível, use um nome novo com sufixo curto do SHA e registre-o.
3. Controle. Crie a partir de BASE uma árvore descartável para build e análise,
   sem checkout dos arquivos do fork experimental. Use git worktree destacado,
   clone local ou git archive. Identifique o método e qualquer efeito na versão
   gerada. Mantenha índices, builds e ferramentas fora do checkout de Diego.

Faça as alterações versionadas apenas no laboratório, em
experiments/upstream-intelligence/01-tools/. Não incorpore os commits da série
anterior. Registre SPEC.md, BASE.md, EXPERIMENTS.md, README.md, REPORT.md,
casos mínimos, scripts e resultados compactos em results/. Registre a origem
da série em BASE.md com SHAs, caminhos e instruções de retomada. Use o próprio
diretório como índice desta etapa. Não copie o AGENTS.md, os roteiros nem o
SPIKE-MAIN.md da linha AST para o controle oficial.

Verifique com git diff, ls-tree e hashes que src, include, config, utils e testes
do controle vieram do oficial. Antes de publicar resultados, prove que o diff
versionado do laboratório contra BASE se limita à pasta autorizada. Confira que
as referências antigas mantiveram as pontas locais registradas.

## 3. Regra metodológica central

Nenhuma ferramenta avaliada pode depender de código do fork experimental.
Execute as provas em ambiente limpo, sem PYTHONPATH, PATH, arquivos gerados,
headers, binários, scripts ou caches apontando para os experimentos anteriores.
Registre os caminhos efetivos de compilador, hbmk2, clangd e dependências.
Faça uma prova de reprodução a partir de um export limpo do oficial e apenas
da pasta do novo experimento. Detecte e reporte dependências acidentais.

O objetivo é evitar uma segunda implementação da linguagem que possa divergir
do compilador. Não recrie em Python ou outra linguagem o léxico, as produções,
a pilha de reduções, as regras do pré-processador ou a resolução de nomes.
Não instrumente o C gerado por Bison, não aplique patches ao Harbour e não
carregue tests/ast, asthook.c, query.py ou projetores dos spikes anteriores.
Python é permitido para orquestrar processos, transportar LSP/JSON-RPC,
medir e validar saídas estruturadas. Uma busca textual localiza candidatos.
Não a apresente como prova de vínculo.

Um parser independente já existente pode ser investigado como ferramenta de
terceiros. Declare de onde vem sua gramática, como acompanha o upstream e o
risco de drift. Compare com o compilador oficial antes de confiar no resultado.
Não introduza uma gramática paralela própria. Se o upstream não expuser um fato,
registre a lacuna e a evidência necessária para obtê-lo em outra etapa.

## 4. Primeiro spike — ferramentas que funcionam no upstream sem alterações

Antes dos testes registre em EXPERIMENTS.md perguntas, previsões, controles
negativos, critérios de refutação e como julgar cada resposta. Comece com
ferramentas já disponíveis ao Codex nesta sessão. Registre se há LSP, integração
nativa ou MCP realmente invocável. Não conclua pela presença de configuração.

### A. Linha de base

Use Git, rg e leitura dirigida para resolver as perguntas abaixo. Registre o que
foi encontrado textualmente, o que exigiu leitura e o que depende de execução.
Mantenha saídas curtas. Não leia respostas dos spikes anteriores como gabarito.

### B. Build oficial e observação nativa

Leia os Makefiles e a documentação da revisão. Faça um build reproduzível no
controle, preferencialmente Linux/GCC quando disponível. Execute hbtest desse
build e registre contagens e limitações. Verifique no próprio executável o suporte
a PPO, PPT, dependências, C gerado, HRB e diagnósticos. Teste as saídas pertinentes
em programas mínimos próprios. Verifique hbmk2, perfis, includes, variantes e
as ferramentas de análise ou introspecção já existentes no upstream.

### C. Navegação em C

Gere compile_commands.json capturando o build real, com intercept-build, Bear
ou equivalente compatível. Valide receitas, caminhos, headers, gerados e perfis.
Execute clangd diretamente via LSP, com cliente existente ou transporte mínimo
independente. Teste definição, referências e incoming/outgoing calls conforme
suporte anunciado. Verifique a conclusão da indexação e repita consultas de
controle até estabilização. Compare VM simples e MT em índices isolados.

Avalie Clang AST nativa para ligação de inicializadores de RDDFUNCS. Prefira
consultas do Clang ou leitura de seus fatos estruturados. Registre explicitamente
o limite entre função associada estaticamente, slot nulo, herança e alvo dinâmico.

### D. Ferramentas de terceiros

Teste Serena sobre o mesmo perfil C se houver instalação e transporte viáveis,
sem alterar configurações permanentes do Codex. Diferencie ferramenta integrada
à sessão de cliente externo de prova. Inclua o custo do adaptador e verifique a
identidade do símbolo gerado por HB_FUNC.

Investigue projetos atuais já disponíveis, priorizando servidores de linguagem
Harbour/xBase e ferramentas que reutilizem o compilador. Consulte fontes oficiais,
código e versão dos candidatos. Verifique as opções reais do Codex, extensões
Harbour, Universal Ctags, GNU Global, cscope, Tree-sitter, SCIP e soluções de
busca semântica local conforme pertinência. Não instale tudo indiscriminadamente.
Escolha pelo menos um candidato Harbour viável para teste operacional, se houver.
Se não houver, demonstre por que os candidatos mais promissores falharam na
triagem. Para as ferramentas apenas pesquisadas, registre essa condição.

Priorize correção, integração com o Codex, custo de manutenção e ausência de
drift. Uma extensão que só colore código não satisfaz navegação semântica.
Use instalações isoladas, sem APIs pagas nem upload de fontes. Registre bloqueios
por ferramenta e execute o restante. Restrinja a pesquisa ampla ao necessário
para selecionar candidatos. A API do TypeScript 7.1 é uma referência de desenho
para uma fase subsequente, não uma dependência deste experimento.

## 5. Perguntas discriminantes

1. Qual é a definição de hb_itemCopy e quais chamadores são confirmados em cada
   perfil? Inclua um uso exclusivo da VM MT e um falso positivo textual.
2. Como SEEK vira dbSeek, chega a HB_FUNC, atravessa SELF_SEEK e encontra o
   método do driver? Identifique em qual etapa cada ferramenta deixa de ajudar.
   Teste um driver com implementação direta e um slot nulo ou herdado.
3. O que uma consulta por HB_FUN_DBSEEK retorna? Inclua outra função HB_FUNC
   como controle negativo. Compare expansão, definição e referências.
4. Em dois PRGs, use homônimos público e estático e um CH compartilhado.
   Determine o que as ferramentas conseguem demonstrar sobre o destino em
   perfis distintos. Confirme por execução com saídas distintas.
5. Em IIF com condição constante, procure uma chamada escrita e eliminada.
   Separe existência física, expansão, reconhecimento, destino e emissão.
6. Use uma regra de PP que duplique um argumento. Meça ocorrências em código
   expandido, intervalos editáveis e capacidade de recuperar origem física.
7. Experimente consulta pelo nome recebido em runtime e uma renomeação em cópia
   privada. Verifique a saída com nome antigo e novo. Registre o limite estático.
8. Acrescente dois casos inéditos escolhidos depois da triagem, um C e um Harbour.
   Pelo menos um deve envolver uma tarefa concreta no core oficial.

Crie as fixtures do zero, em arquivos mínimos. Para cada resposta, cite a revisão,
o perfil e o trecho ou comando que a demonstra. Marque "desconhecido" se faltar
evidência. Não atribua à ferramenta uma conclusão reconstruída pelo agente.

## 6. Medição e decisão

Apresente uma matriz tarefa × ferramenta. Registre acertos, falsos positivos,
ausências verificáveis, ambiguidades e limites. Compare destinos reais com o
oráculo por módulo, escopo, nome e posição quando disponível. Verifique candidatos
incorretos com pelo menos um controle negativo. Não use contagem de hits como
prova de completude. Distinga o tempo de implantação, consultas frias e aquecidas,
bytes brutos, texto entregue ao agente e trabalho humano de interpretação.
Só registre créditos e tokens quando observáveis. Identifique viés de aprendizado
de uma sessão única. Registre modelo, esforço e velocidade conforme declaração
explícita do operador ou telemetria, separando ambas as fontes.

Recomende a menor combinação de ferramentas para o Codex trabalhar hoje sobre
o core oficial. Classifique separadamente C, Harbour, pré-processador e transições
entre linguagens. Se faltar um dado, identifique a primeira fronteira em que ele
desaparece e proponha um teste futuro para obtê-lo. Uma eventual instrumentação
nativa mínima exige uma nova hipótese e nova etapa. Não a implemente aqui.

## 7. Entrega

Entregue o relatório em português com resumo executivo, fontes, versões,
procedimentos, tabela de evidências, limitações e recomendação. Inclua uma seção
“Como usar no Codex hoje” com comandos realmente testados e outra sobre o risco
de drift de cada candidato. Preserve resultados reproduzíveis e pequenos.
Valide a reprodução com fontes oficiais limpos. Se houver bloqueio, diga qual
foi e quais partes ficaram sem demonstração. Não invente resultados.

Faça commits locais específicos da nova pasta, confira o diff contra BASE e o
estado final dos checkouts. Informe no chat os caminhos absolutos do checkout
principal, do laboratório e do relatório, branch e SHA de cada um, ferramentas
que efetivamente funcionaram, lacunas e próximo experimento sugerido. Inclua
comandos de leitura para localizar novamente a linha AST e o novo laboratório.
Pare ao concluir o primeiro spike. Aguarde autorização para publicar.
