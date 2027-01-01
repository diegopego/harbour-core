# Autoridade do HBCI · revisão S2

A implementação oficial 4b1fbdf964b8520ccd3a03d710512e50df682f53 decide
a linguagem. O overlay privado observa decisões no mesmo processo. É
proibido reproduzir lexer, gramática, PP, AST, pilha, aridade, resolução
ou tipos, inclusive por geradores e tabelas. Uma coincidência diferencial
pode refutar uma hipótese e não confere autoridade.

## Controle de regressão

Na raiz execute `bash experiments/upstream-intelligence/hbci/regression.sh check`
para conferir a árvore e `bash experiments/upstream-intelligence/hbci/regression.sh all`
para a campanha. O teste operacional tests/regression.py executa a mesma
guarda antes do oráculo histórico. A verificação abrange o checkout, o
índice Git e arquivos novos não ignorados, exceto MAPA-HARBOUR e o próprio
recibo de revisão. Em hbci e 76-80-diagnostics inclui também ignorados, inclusive
caches Python. Para a instalação use o verificador externo de INSTALL.md.
Resultados publicados, controles e oráculos ficam fora do runtime.

O inventário de caminhos é a árvore da revisão indicada em
authority-review.json. A verificação recusa qualquer diferença, mesmo
documental, até triagem. O custo é aceitar falsos alarmes para detectar
um consumidor novo sem conhecer sua linguagem. O verificador não oferece
comando de atualização. Para mudar a referência, examine o diff integral
desde a revisão, refaça a revisão de produtores e consumidores de
[80A–E](../80a-80e-authority/rules.json), atualize neste arquivo decisões,
evidência, hipóteses, testes e retiradas e registre a alteração junto
com a revisão técnica em commit. Em commit posterior registre manualmente
o SHA desse commit, SHA-256 deste documento, escopo e decisão explícita
de autoridade. O controle exige ancestralidade e alteração do inventário
no commit indicado. Um hash permite detectar mudança. Não avalia o mérito
da revisão nem autentica o revisor. Quem controla o checkout e a referência
pode alterar ambos. Não regenere locks históricos.

## Inventário ativo

Caminhos de código relativos a hbci_runtime. Inclui os consumidores
históricos de rules.json, com decisões atualizadas abaixo. Testes
relativos ao laboratório s1-integrity ou ao ciclo citado.

|IDs|Decisão e produtor|Consumidores e hipótese permitida|Evidência, teste e limite|
|---|---|---|---|
|O01, V01|harbour.y, hbmain.c, hbcomp.c e hbexprb.c via compiler.patch e observer.c emitem identidades, escopos, vínculos e eventos|transport.decode, live.import_run, project, queries, expression_origin. Somente dentro da coleta validada|N1, controls.sh, lifetime.py e native-expressions/controls.py. Rejeitar perda, conflito ou geração trocada|
|O01, V01, I01|AsType e inserção de variável no Core, token e HB_VARTYPE|declared_type.query lê LOCAL e formal com recibo por geração, declaração, receita, produtos e origens. preview verifica antes de recompilar|probe.py, extra.py, native-declarations/controls.py. Omissão, evento ausente e tipo explícito são distintos|
|N01–03, M01|ppcore.c e authority.c projetam grafia. build.constants compila constantes. hb_compPCodeSize dá comprimento|authority, transport, audit, diagnostics, dispatch, queries, call_graph e preview. Filtro nominal de macro limitado. Restrições de entrada não resolvem nomes|80A test_origin, N2B/C e N3. Prévia exige vínculos e trilha coerentes nas três compilações, sem escrita|
|D02, N01, O01|scope.parent e invocation do compilador|audit.collect, ../76-80-diagnostics/migration.compare e policy.evaluate. Continuidade física única por projeto, unidade, receita, perfil, dependências e cadeia nativa|gate.py e migrate.py. Identidade owners-v2, sem IDs persistidos entre gerações. Irmãos anônimos ou prefixo divergente exigem revisão. Recolher baselines e autorizar novamente cada exceção antiga|
|D01, N02, U01|Símbolo e pFunc locais, membros da receita observada|project.relation_rows, call_graph, call_relations.describe. Um catálogo entre unidades oferece candidatos|native-call-relations/multi.py. Falta seleção por receita, ocorrência, símbolo, membro e produto|
|V01, O01, D01|Laço real de hb_compExprUseArgList, despacho, slot e quadro do Core|Junção fixed de call_relations.describe limitada à testemunha original da [prova N4](../native-call-relations/PROOF.md). A lista pertence à emissão corrente e perde a associação ao retornar ou liberar. Donos concorrentes não autorizam push|cuts.sh, lifetime.py, native-call-relations/removal.py. Não ampliar as regras de chamada. Por caminho faltam definições alcançáveis e retorno executado|
|I01, D02|Fatos e lacunas das consultas|cli, guard.py, call-client.prg, expression-client.prg, rename-client.prg e ../51-55-calls/client.prg. Transporte e validação sem inferência|review.sh e extra.py. Concordância não é oráculo independente. Conferir estado e cardinalidade|
|S01–04, C01–02, V02|Sem autoridade geral para transferência, registro de classe ou alias|effects, value_flow, rename antigo e modelos de 60B/C retirados ou históricos. dispatch recebe relatos, fields e classes preservam lacunas|Falhas de catálogo, R2/cases.py e adoção. Nenhuma exceção após 80E. Trust, sessão incompleta e anotações históricas não certificam valores|
|O01, I01|install.py, build.py, integrity.py e recibo externo|doctor e verify usam referência separada da versão ativa|installation.py. Retirar a alegação plena sem recibo ou diante de divergência. Não cobre adulteração coordenada|

## Revisão S2 do produto

Revistos consumidores e retiradas de 80A–E. I01, D02 e V01 afetam
expression_origin.query, call_relations.describe, guard.publish e
guard.usable. transport.decode exige owner, posição e categoria do evento
formal e extremidades vivas em edge. O produtor expõe a posição no quadro,
o token e o pai direto, sem ampliar fixed. CLI e call-client transportam.
probe.py confronta formas válidas e cortes inclusive com checksum novo.
Retirar a associação se faltar o testemunho. Este contrato não decide
papéis da linguagem, execução, classe, valor ou seleção externa.

Exigir árvore revista seguida de um commit exclusivo do recibo. Conferir
HEAD e índice do recibo, inclusive texto de escopo. A revisão humana
deve incluir o próprio verificador e o diff desde a última referência
externa aceita. Executar o verificador de origem confiável antes de
confiar no código alterado. Um invasor que substitui o ponto de entrada
pode fazê-lo sempre sair zero. Comparar com SHA externo antes de executar.
Arquivos ignorados no diretório do instalador ou da política também
podem afetar importações. Usar -B e diretório de caches externo.

### S2.4 · Retornos condicionais

O01, V01. A escolha de IIF permanece em src/compiler/complex.c, linhas
1226 e 1262 do Core oficial. O overlay copia o token após a decisão
para a localização já usada por hbci_return. Não classifica o texto.
Consumidores são transport, expression_origin, call_relations e guard.
Sem alterar o caminho de preview. Contraprova em browse.prg, chamada
356 e quatro palavras RETURN em ExitKey. Conservar também a forma IF
decidida pelo lexer. A existência de retornos continua sem demonstrar
exaustividade de todas as expressões ou caminhos executados.

Revistos os campos exigidos de fornecedor, quadro, retorno, resumo e
arestas no contrato 2. O01 e I01 limitam o uso ao JSON conhecido.
A suíte sites compara papéis com HB_ET_VARREF no compilador privado,
declarações e origens físicas. C01 e C02 mantêm a retirada do catálogo.

## Fechamento S2

Produto 498678e22403d1d0a2dba586e5a6824bf46382da. Revisão do diff
desde S1, inclusive regras e consumidores de 80A–E, sem alteração das
retiradas. O01, V01, I01, C01 e D02. Entradas novas em s2-integrity
são externas ao pacote. fresh, editor, wire, sites e catalog confrontam
identidades, eventos reais e cortes. As sondas de lifetime e 80I só
existem na construção temporária. Não há autoverificação de procedência
por checksum. Rejeitar dispensa sem testemunho owners-v2. Não ampliar
a autoridade lexical a mensagens, registros ou valores. Os resultados
e pendências estão no [relatório](../s2-integrity/REPORT.md). A referência
de produto permanece fixa mesmo que o recibo de revisão avance.

## N5.1 · Linha de base

Mandato da raiz e cópia em native-registration, oráculo CRITERIA e
fixture control.prg revistos. Conferidos os 17 itens e consumidores
de rules.json. Nenhuma alteração de produtor ou consumidor instalado
desde f301eedfa1. C01 e C02 continuam retirados. A fixture só pode
executar no isolamento do laboratório. A autorização limita-se a N5.

## N5.3 · Revisão do produto

Revisados o diff desde 35230953, inventário e consumidores dos 17 IDs
de 80A–E. O01 e V01, compiler.patch observa ObjectMethod após a
associação oficial em expropt1.c, DecMethod após hb_compMethodAdd e
a faixa real de hb_pp_patternReplace. observer.c envia identidades
vivas, literal limitado e posições da lista. Reusa hbci_operands na
soma de argumento de envio, sem ampliar fixed. transport.decode
valida eventos e contagem em relations, preserva origem dos escopos.
live.relation_digest cobre os novos fatos. D01, C01 e C02,
registration.py apresenta ao lado do envio somente o alvo local de
invoke F com pFunc e tabela concordantes. As declarações e entradas
do padrão PP são independentes. Não há regra de identificação de classe
ou protocolo de registro. Retirar a associação se perder a identidade
ou seleção. I01, queries, cli e registration-client transportam. ABI 16,
instalador 0.16.0, guarda 2 lê 15 e 16. Testar permutação, CH, cortes,
integridade, TabCount e painel S2. Sem mudança em política, distribuição
oficial, prévia ou retiradas. tools.sh e watch.gdb externos só observam
controle sintético, sem importar relatos de frame no produto.

## N5.4 · Ensaios externos

Revistos diff desde 5bb001989c, regras e consumidores de 80A–E. O01,
I01, D01 e C01. challenge.py e negative.py criam fontes externas e
comparam IDs e recusas na CLI e no cliente. cuts.py suprime produtores
em exports descartáveis, verify.py mede as pontas restantes. parity.py
confere diagnóstico, produtos e transporte. link.py confronta artefatos
no mesmo snapshot usando bridge, geração e símbolo. Não atribui classe.
locked e tools.sh exercitam exclusivamente as fixtures revistas em
namespace sem rede. Sem relatório de sessão importado. regression.sh
aponta para reproduce.sh, que preserva os oráculos S2 e o congelamento
histórico. O negativo de ABI futura usa 17 no executor temporário.
Nenhuma mudança no pacote congelado ou retirada de controle.

## Fechamento N5

Revistos o diff desde a base externa f301eedfa1, os 17 grupos e
consumidores de 80A–E e a campanha de 95e7eaf754. Produto exclusivo
5bb001989cd4765b9a3399f57353eee9d001083e. O01 e I01, s2guard.sh
mede compatibilidade de versões, session_controls.py verifica a ordem
de transcrições contra a fixture controlada e o hash local. Ambos
são controles externos sem autoridade sobre a linguagem. C01, C02,
D01 e U01, manter as retiradas. O ELF confirma a referência local
somente na receita examinada. Nenhuma associação por nome ou sessão
importada. Relatório, prompt e resultados não entram na instalação.
Conferir [evidências e falhas](../native-registration/REPORT.md) e
a [consulta](REGISTRATION.md). Sem aprovação global.

## N6.1–2

Revisão desde 1ebe3f2592, 17 grupos e consumidores 80A–E.
Mandato, casos e controles externos. O01, D01, U01, sem mudança
instalada. Não estender layout, classes ou regras de resolução.

## N6.3 · Produto

Revistos diff desde a base e os consumidores dos 17 grupos 80A–E.
O01, V01 e D01. product.query consome expression_origin e describe,
mesma seleção C por identidade na geração, sem tocar o contrato 2 ou
usar candidatos para escolher. F permanece sem invocação. I01, CLI,
product-client e instalador 0.16.1, mesma ABI 16. U01 no mesmo layout
Linux x86-64 medido por native.layout, table, elf e link_claim. A nova
coleta confronta o objeto efetivo, C pré-processado, mapa, diagnóstico
e ELF final. O hbmk2 confiado decide a receita, GCC e GNU ld decidem
artefatos. Sem promessa de paridade em outro alvo. Recibo no índice
com origem distinta e geração do consumidor no payload. queries impede
uso como replay. Retirar a escolha se faltar geração, recibo, entrada ou
definição estática. Testar ordens, cortes, referência e cliente após SHA.
Nenhuma mudança nas retiradas C01–02, S01–04 ou na política.

## N6.4 · Verificação externa

Conferidos inventário, consumidores 80A–E e diff desde 062f4469a0.
I01 e U01. check.py e extra.sh comparam o produto a nm, objdump,
ar e referências cruzadas de outro link sob receita controlada.
A segunda ligação não substitui a primeira. Cortes no índice privado
e nos artefatos. Cliente não é oráculo. regression.sh entra no lançador
que preserva as asserções de N5, fixa SPEC anterior pela base e adapta
o caminho de produto e montagem histórica só em /tmp. Sem mudança no
pacote ou ampliação de autoridade.

## Fechamento N6

Revisão integral desde 1ebe3f2592262314299e23a47d98fb4572b69ceb.
Verificador e regras históricas intactos. Conferidos os 17 grupos,
consumidores, produto 062f4469a0, campanha 6549109ada, documentação
e evidências. O01, I01 e U01. dynamic.sh consulta símbolo importado,
twins.sh distingue archives com ELF idêntico, bytes.py compara seções
opacas de fixtures privadas sem interpretar P-code. Nenhum importa
escolhas para o produto. Lançador temporário já herda a raiz.
Sem alterações de autoridade de decisão do Harbour, hbmk2 ou GNU ld.
Manter limites, retiradas e três falhas descritas no
[relatório N6](../native-product-provider/REPORT.md).

## N7.1

Revistos desde a7b86aac98 os 17 grupos e consumidores 80A–E, mandato,
critérios e entradas sintéticas isoladas. Sem alteração de autoridade
ou do pacote. D01 e U01 continuam exigindo prova independente do catálogo.

## N7.2–3 · Produto

Revistos diff desde a7b86aac98 e os 17 grupos e consumidores 80A–E.
O01, V01 e D01. product.collect repete a conferência C/objeto de N6
por geração aceita e exige presença no comando único e LOAD. U01 usa
o mesmo layout e link_claim, sem ampliar o alvo. product.physical exige
a própria relocação do provedor, entrada ELF definida, target e
table_owner observados, token físico e escopo na coleta validada.
expression_origin.query restringe por owner_id direto, sem inferir
contenção ou unir blocos. Retirar o elo sem qualquer testemunha.
I01, cli e cliente de processo transportam IDs contextualizados no
formato 2. Testes previstos em CRITERIA. Instalador 0.16.2, ABI 16.
Sem mudança em overlay, política, classes, pilha, VM ou edição.

## N7.4 · Entrada da campanha

Revistos desde c14140266e os consumidores 80A–E e o lançador. I01,
regression.sh entra na campanha com SPEC de N6 fixada pela base, pacote
congelado e montagem histórica restrita a /tmp. Nenhum teste histórico
alterado. Modo prior para a regressão antes dos desafios externos.

## N7.4 · Correção do proprietário

Revistos diff e consumidores dos 17 grupos desde 78af60617d. O01 e
D01. Um bloco de teste mostrou owner_id 18 na criação da expressão e
owner 33 na emissão. O filtro inicial por criação não sustentava a
atribuição direta. expression_origin passa a exigir dono único das
seleções nativas no corpo solicitado. product.query conserva a criação
e expõe emission_scope e parent da coleta, sem inferir por posição.
Sem seleção não há atribuição de corpo. Retestar após congelamento com
blocos, bifurcação e ciclo variados. ABI 16, I01 sem mudança de cliente.

## N7.4–5 · Painel externo

Revistos os 17 grupos e consumidores 80A–E, diff desde 4c442d5b5e e
lançadores legados. I01, O01 e U01. check.py compara CLI, cliente,
strace, objdump, nm e entradas físicas prescritas. Recibos contrafactuais
são privados e retirados após o teste. formats.py altera somente a saída
observada no processo de teste. core.sh exige recusa do plano misto.
O guia e a pergunta não acrescentam decisões de linguagem. Sem alterações
instaladas desde o novo congelamento. Conferir versão pela referência.

## Fechamento N7

Revisão integral desde a7b86aac98, referência externa do pacote N6,
inventário e consumidores dos 17 grupos 80A–E, novo congelamento
4c442d5b5ea96a848469bc2c0d08bb9166546660 e campanha b1c57ff50b.
O01, D01, I01, U01 e V01. A derivação exige emissão, objeto e definição
na construção indicada. Provas, métricas e JSON de regressão são
externos ao pacote. O bloco de oak refuta a suficiência do proprietário
de criação. A macro de expanded retira a coordenada sem retirar o link.
Os HBP mistos ou recusados ficam fora. Mantidos o verificador, testes
históricos, política e retiradas S01–04, C01–02 e V02. Sem promoção
de execução ou valores. Ver [limites](../native-single-build/REPORT.md).

## S3.1

Conferidos os 17 grupos e consumidores de 80A–E desde 3ce0d3c752.
I01 e U01. census.py localiza descritores, history.sh monta somente
entradas divergentes, índice e HEAD históricos para executar as guardas
originais em área privada. Sem autoridade positiva. N7 permaneceu
inalterado. A guarda inicial da árvore em transição rejeitou as SPEC.

## S3.2 · Fronteiras

Revisão dos 17 grupos e consumidores 80A–E e do diff desde f7ae0a6d36.
O01 e U01. hbmk-event.patch comunica vetores da chamada integrada
em canal privado v1 e recusa busca HBC. coordinator.invoke distingue
plano de execução. driver.py transporta argv, status, hashes antes e
depois de objcopy e marcadores locais. elf64.py lê GElf em libelf.so.1,
evidence.py exige comparação com controle original, depfiles, layout
e duas relocações. native.layout recebe leitor explícito. Sem autorização
para inferir seleção por nomes. Retirar no primeiro elo divergente.
Revisadas receitas de original.sh. O linker de multifnc aceita conflito
somente no controle externo. Ver decisões e recorte em s3-native-evidence.

## S3.3 · Produto e migração

Conferidos o diff desde fde7e93f1b e a transição inteira desde
3ce0d3c752, regras e consumidores 80A–E. I01, O01, D01, U01 e V01.
Instalação 0.17.0 registra ferramentas por conteúdo e compila o
coordenador em /tmp com Core construído. build e install deixam de
testar banners. Identidade pública de receita inclui o protocolo.
workspace encaminha apenas opt-in para eventos, live retira hashes
de diagnósticos nessa rota e recusa pragma de emissão. ABI 16 mantida.
Estado 2 e SQLite 201. product.collect exige contexto, receita por
geração, execução, paridade de objeto, depfiles e GElf. A seleção fica
no recibo v3, vinculado ao conjunto de entradas e à cópia independente
em disco. physical mantém os requisitos N7 de dono e token. CLI,
expression_origin, queries e product-client preservam o escopo
contextualizado. product_guard exige resposta atual única e consulta
idêntica por processo confiável. Rejeitar outros produtores e versões.
Sem observar despacho, execução ou transferência. observe-link e o
acesso ao contexto bridge estão bloqueados. Sem ampliar N01–03,
S01–04, C01–02, V02, M01 ou D02. Pacotes e múltiplas definições
ficam fora. Conferir desafios, documentação e verificador após SHA.

## S3.4 · Revisão para campanha

Diff desde o produto c60de451e96c9f3be2c8a35d7c6fc4bdd0d91b07
e conferência contra 3ce0d3c752. Verificador e congelamentos 80A–E
intactos. Revistos os 17 grupos e consumidores. O01, I01, D01, U01.
Lançador entra no painel S3 com SPEC histórica ancorada. history.sh
executa N7 em montagem privada, transition.sh testa o índice anterior.
boundary.py e noise.sh perturbam saídas só em processos de laboratório.
oracle.sh compara nm e objdump somente como contraprova externa.
cuts.py suprime fatos e check.py altera cópias privadas e desafia
a guarda por posição e ID. reserve.sh separa o HBX recusado da
biblioteca criada. private, synthetic e current não entram no prefixo.
Revisados projetos, auxiliares, fixtures e clientes sem execução dos
produtos. Sem mudança de pacote após SHA. Mantidas todas as retiradas.

## S3.4 · Isolamento do histórico

Revisão desde 3444f34f85 e dos 17 grupos de 80A–E. I01 e U01.
A montagem de dois arquivos do Git não manteve a visão do índice
histórico durante uma campanha. O recibo foi rejeitado corretamente.
Montar o diretório de metadados na visão privada com HEAD e índice
da base, objetos e info do checkout em leitura. Sem outro checkout,
mudança das expectativas ou escrita no Git do usuário. A guarda interna
e os onze desvios passaram nessa montagem. Verificados guia, cliente
instalado, pergunta, inventário e prova compacta do hbtest. Sem alteração
do produto ou das retiradas. Reexecutar check e all.

## S3.5 · Revisão de entrega

Desde 0fcfd13d93960c85ec05586cf0c9df3583228767, revistos relatório,
orientações, resultados e archives.sh. O complemento consome index e
product-provider do prefixo, não produz evidência e não entra no pacote.
Preserva unknown para as duas referências RTL e exige recusa HBC nos
quatro controles do laboratório histórico. U01, I01 e O01 sem nova
atribuição. Revisados os consumidores dos 17 grupos contra rules.json
e freeze.json. Sem alteração no inventário 80A–E, verificador ou fontes
oficiais desde a base. Pacote idêntico a c60de451e9. Campanha completa
em 0fcfd13d93, referência externa antes e depois, onze desvios recusados,
três falhas históricas ainda presentes. Permanecem as suspensões e a
separação entre prova de link, origem física, candidato e execução.

## S4.3 · Produto congelável

Diff desde 78242395c5, conferidos inventário e consumidores dos 17
grupos 80A–E. U01, O01, D01 e I01. S3 continua em v3 sem --archive.
A extensão v4 usa driver v2 na ligação montada, archive.instrument,
resolve e join, evidence.execute, product.collect e query, cli e
product_guard. Cópia sob montagem privada, depfiles, GElf, intervenção
local e comparação de controles conforme decisões S4. Somente
contribuição marcada e definição no destino do slot. Sem origem física
para archive. Verificar prefixo 0.18.0 e recibo independente. Sem
mudança no compilador, hbmk2, veto HBC, rotas retiradas ou suspensões.
Testar perda de etiqueta, alternativas e reserva depois do SHA.

## S4.4 · Painel e campanha

Revistos alterações desde 55072381dd e conjunto desde 78242395c5.
Conferidos os 17 grupos, regras e consumidores 80A–E. I01, O01, U01,
D01. regression.sh inclui o painel atual e a montagem S3 histórica.
panel.py lê a consulta instalada e verifica binários por ar p e
struct, sem fornecer dados ao produto. adversarial.py isola junção
ELF em fixtures C sem execução. cuts.py retira fatos antes do recibo.
presentation.sh estende os limites S3 a bwrap e ao sítio em console.o.
Sem entrada no prefixo. Testar guarda de árvore e referência externa.
Produto inalterado. Manter suspensões e controles anteriores.

## S4.4 · Leitor de histórico

Revisto diff desde 5339e6e92e e consumidores 80A–E, I01 e U01.
queries.context_for_build só admitia origem v3 e impedia listar o novo
histórico. Usar a validação de identidade comum de product para os dois
pares de versão e origem. Sem promover histórico a corrente. A guarda
de contexto sem geração permanece, assim como todas as exigências de
product.query. Sem mudança de seleção ou regra de linguagem. Recongelar
e ensaiar reservas de CRITERIA, controles e referência externa.

## S4.4 · Segundo painel

Conferidos congelamento d8ce5897c8 e extensão de panel.py. Leitura
histórica mista, recusa de contexto uses, segunda unidade de reserva e
exclusões. Sem produtor instalado novo desde o SHA. I01, U01 e 17
grupos conferidos, expectativas históricas mantidas. Repetir campanha.

## S4.4 · Cardinalidade de builds

Revisão desde 9ca142def7 e dos 17 grupos 80A–E. I01. queries.query
já separava a identidade do build da identidade semântica. O valor
descartado para selection também chegava a project.observation_rows,
que exige o ID de build para filtrar. Preservar o argumento original
nessa passagem. Todos os demais comandos já recebiam esse valor.
Sem nova autoridade, modificação do produto ELF ou das suspensões.

## S4.4 · Campanha após correção

Revistos testes novos de cardinalidade e reservas, consumidores dos
17 grupos e congelamento 23e79d562f. Apenas painel externo desde a
correção. Revalidar os dois formatos, referência e guardas.

## S4.5 · Revisão de entrega

Revistos o diff integral desde 78242395c5 e as alterações desde
af86e8c01c, os 17 grupos e consumidores de rules e freeze. Sem
alteração instalada desde 23e79d562f. U01, D01, I01 e O01.
intervention.py compara bytes, seções e intervenção em laboratório.
extra.py testa homônimos dentro do arquivo, formatos e GC. update.py
mede somente a receita privada. compare.py confronta dados estruturados
com o resumo de regressão S3. Nenhum deles alimenta decisões do pacote.
Amostras, pergunta, guia e plano sem autoridade semântica. Conferidos
check e all na campanha af86e8c01c, verificação externa, perda e
restauração de testemunhas. Mantidos os limites de S3 para a via
direta, os controles de deriva, três falhas históricas e suspensões.

## N8.1–3 · Fotografia de fluxo

Revisão do diff desde 895acf3c, dos 17 grupos de rules.json e dos
consumidores de freeze.json. I01 e U01, archive_wire converte somente
os dois inteiros e exige product_guard sem alteração antes e depois.
O01, M01, S01, V01, D01, D02. compiler.patch usa o iterador oficial
de hbdead com supressão da escrita no ensaio prévio, sem decodificar
destinos no consumidor. observer.c associa a marca de linha ao módulo
do compilador no mesmo frame e offset e libera a associação no fim
do dono. Canal privado F1 e ABI 16 são distintos. flow.py reexecuta
a receita, confere dependências e percurso em duplicata e contrai
cadeias lineares. Nenhuma passagem pelo catálogo retirado. Plano S3
apenas para selecionar opções, sem inferência sobre o link. CLI e
flow-client só projetam relações. Exigir testes de remoção, troca
de alvo, geração, instalação e paridade. Mantidas as retiradas de
80E e suspensões fora de N8.

## N8.4 · Transporte integral da seleção singular

Confronto com a página real de OutStd e os 17 grupos, I01 e U01.
O primeiro adaptador omitiu as cópias nos candidatos e a comparação
integral de product_guard recusou a reserialização. Aplicar a mesma
conversão aos mesmos dois campos nos candidatos, inclusive quando
faltar âncora. Não mudar product, seleção, guarda ou contrato v4.
Repetir ensaio Node e variar a reserva após novo congelamento.

## N8.4–5 · Campanha do congelamento 66b12ade04

Revistos diff, 17 grupos e consumidores 80A–E, em particular O01,
I01, U01, V01, S01 e M01. check.py inspeciona relações instaladas
contra previsões manuais e intervém apenas na segunda coleta privada.
parity.py compara bytes sem usá-los para avaliar o grafo. wire.sh
e wire.js exercitam a consulta via Harbour, Python e Number. Sem
produção de evidência por esses clientes. regression.sh agora chama
a campanha N8 que monta a base S4 histórica em leitura e roda ainda
o trecho isolado original S4 com a versão atual. Nenhuma alteração
em oráculos ou guardas. Validar instalação externa, perda, reservas
e regressões completas. Suspensões preservadas.

## N8.5 · Revisão final

Revistos o conjunto desde 895acf3cd18d1798f84ee7a2af1a6dc45fafce42,
os 17 grupos e consumidores de rules e freeze e o complemento após
2821dffa77. Sem mudança em install.py ou hbci_runtime desde
66b12ade04d1bb9c5cb6859acf31632c4a83d8bd. O01, I01, M01, S01,
D01, D02 e U01. census.py enumera candidatos do diretório, requer
o evento da receita na consulta. graphs.py extrai relações por marca,
profiles.py separa as fases e make.py mede o alvo oficial browse.c
em ambiente privado. decimal.sh e decimal.prg transportam a página
e exercitam a guarda sem mudar a seleção. Dados, exemplos, pergunta
e plano sem uso semântico pelo pacote. Ver inventário N8 e relatório.
check e all retornaram 0 em 2821dffa77, referência externa verificada,
11 intervenções de drift recusadas e resumo idêntico a S4. Adoção
11/12, três falhas estritas mantidas. Fora do fluxo normal limitado
e do transporte explícito, nenhuma nova autoridade ou autorização.
