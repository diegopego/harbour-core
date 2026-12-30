# HBCI S2 · Integridade da consulta estrutural

**Resultado parcial.** O contrato corrige a liberação indevida no consumidor.
A instalação recupera três retornos perdidos. Persistem três falhas estritas,
uma pergunta de adoção e uma lacuna de operando na amostra adicional.
O ID dá acesso à chamada dentro da geração. Não certifica execução.

## Proveniência e reprodução

Base 04a14ccd1e996232e26197fc27cc8dc85c6d8c05. Índice limpo, somente
SPIKE-MAIN.md substituído na raiz. Branch experiment/hbci-s2-contracts-integrity
novo, sem referência remota inicial. Mandato e6ede55150, critérios e5cfe0a1a2,
contrato 3461b48d82, primeiro congelamento 0f575f2a83, recibo 98cb50cc8a.
Amostra real motivou o segundo congelamento
**498678e22403d1d0a2dba586e5a6824bf46382da**, recibo 73f2128cf7.
HBCI 0.15.0 ABI 15, release a89c1a316d927d00d5f1df5e, 52 arquivos ativos.
O reprodutor verifica por Git o instalador e runtime inteiros. Relatório,
ensaios externos e recibo final são posteriores. A revisão cc9d65c54 foi
consultada por git show e os roteiros extraídos por archive.

Linux x86-64, checkout com objetos históricos e Core já construído,
Python 3.12, gcc 13, bison 3.8, patch, hbmk2, bubblewrap e namespaces
de usuário e rede. Na raiz limpa, com permissões para unshare, execute

```bash
E=experiments/upstream-intelligence
git status -sb
git log --oneline 04a14ccd1e..HEAD
bash "$E/hbci/regression.sh" check
bash "$E/s2-integrity/reproduce.sh" all
git status -sb
```

O comando imprime o diretório privado. Ver summary e full, além de
regression.log, runtime_link.log e parity.log. Um término normal significa
campanha concluída, com falhas históricas exigidas literalmente. Os scripts
S1 são reutilizados por referência com SHA de produto substituído nos
executores temporários. O teste de congelamento 80E monta seu pacote
histórico e oculta também o laboratório S2. A continuação isolada é
separada das asserções originais. Sem execução de aplicações reais.
O produto instalado não recebe gabaritos. Não houve sessão independente
de outro operador. Os oráculos são externos e os clientes têm produtor comum.

## Matriz de evidências

E indica execução local, I inspeção e P questão ainda sem prova.
[Critérios e controle limpo](CRITERIA.md), [base](before.txt),
[controles](results/s2.txt), [N1 a N4](results/checks.json),
[contrato instalado](../hbci/CALL-RELATIONS.md).

|Etapa|Resultado observado|Limite e decisão|
|---|---|---|
|S2.1 E|Na instalação 0.14.0 release 252c4018a6115d2aca807e05, cópia intacta aceita, assigned sem receptor recusada, mesma cópia com invalid aceita. Das 40 negativas, 22 emitiram ID, uma saiu 0 com linha vazia e 17 recusaram.|Mutação de JSON genuíno. Nenhum indício de papel inválido espontâneo no frontend.|
|S2.2 E|7/7 positivas nas duas versões, atribuição, descarte, dois operandos, argumento e dois retornos. Em S2, 40/40 negativas recusadas com 1, sem stdout ou traceback. Repetidas 38 mutações de objetos com checksum novo. Versão antiga recusada em sete casos e outras seis entradas inválidas recusadas.|Contrato 2 aditivo com validação estrita. Não usar saída 0 da CLI como veredicto.|
|S2.3 E|11/11 desvios detectados. 13 casos S1 de política mais dois controles. Ciclo nativo e i18n observados.|Recusa conservadora em 1/1 alteração posterior independente. Referência externa e revisão humana continuam necessárias.|
|S2.4 E/I|5/5 diferenças lexicais justificadas por posição, dono, declaração, evento e origem, 25 contraprovas. Catálogo retirado, GetReadVar ainda sem prova. Corrigida perda de três retornos em ExitKey.|A suíte atual mede os cinco sítios. Permanecem os três veredictos antigos.|
|S2.5 E/P|Dois congelamentos, duas duplas de fontes inéditas. Testes de instalação, cortes e regressão abaixo.|Sem aprovação global. Cobertura das relações é parcial.|

### Protocolo e confiança

guard.py publica o nome de versão e checksum, compartilha os papéis
com o produtor e valida envelope, estado, cardinalidade, tipos, identidade
de geração, lacunas, provedor, posição, token, emissão, quadro, retorno,
consumidor e receptor. Não há cópia do decisor fixed. Os slots vêm do
evento formal e os vínculos do consumidor das arestas. A associação
pressupõe confirmação individual do push. Não se alteraram códigos
da CLI nem o transporte de call-client.prg. O programa Harbour envia
a resposta à mesma guarda usada na automação em [challenge.py](challenge.py).
Exigir sucesso dos dois processos e manter o JSON original para diagnóstico.

[wire.py](wire.py) retirou um campo por vez em sete respostas, inclusive
metadados auxiliares. 2143/2143 recusas com checksum original. Ao recalcular,
1089 passaram, inclusive omissões internas não exigidas pelo recorte e
reposição do próprio checksum. Uma troca apenas de formais de Dock falhou
mesmo com checksum novo. Inverter também os slots e recompor o checksum
passou. É uma contraprova explícita de autenticidade. Reconsultar o produtor
confiável para confrontar fatos, vínculos auxiliares, atualidade e origem.
O checksum detecta perdas em trânsito e não é uma assinatura.

### Autoridade e identidade

Antes do primeiro commit, montagem privada somente do SPIKE de S1 mostrou
checkout limpo. A troca isolada foi recusada com o diagnóstico de CRITERIA.
Na árvore revista, [drift.py](drift.py) executou o verificador real antes,
durante e depois das mutações. Novos .py e .prg, alterações de guard.py e
call-client.prg, .so ignorado no pacote e ao lado do instalador, remoção
de observer.c, inventário, verificador, README e recibo divergentes
foram todos recusados. O runtime já era varrido. Estendeu-se a busca a
ignorados no instalador e na política, inclusive caches. O recibo agora
tem de coincidir com HEAD e índice e ser a única mudança no commit seguinte.
A alteração documental também exige revisão. Observar [procedimento](../hbci/AUTHORITY.md).
A comparação local detecta mudança se o verificador ainda roda. Não resiste
à substituição coordenada do verificador, ponteiro Git e recibo, a ferramentas
hostis ou a troca depois da leitura. Comparar externamente a referência
e revisar o diff completo, inclusive o mecanismo e o escopo de instalação,
antes de confiar numa atualização. Os congelamentos históricos permanecem.

owners-v2 manteve a dispensa direta, com deslocamento e com bloco estável.
Trocar o dono de Mint para Lime inclusive aninhado deu new, irmãos anônimos,
duplicação, outra unidade, outro perfil e CH transitivo exigiram review.
Mudar apenas 40 para 41 em Tail posterior à chamada em bloco deu review,
código 3 e exceção unmatched. Mesmos bytes deram excepted e 0. A identidade
do bloco cobre o restante da unidade. Não se encurtou a testemunha.
TRAY adulterado recusado por ID e posição. Cortes push e receiver conservam
as outras pontas e a guarda recusa ambos. Ver [execução](results/after.txt).

Em [native.py](native.py) e [sites.py](sites.py) o observador temporário
registra aberturas e desalocações, o tipo real no ponto da marcação e a
cópia após memcpy em include/hbexprb.c. Só durante esse ensaio no prefixo
privado. 240 listas, 218 reutilizações após desalocar, 288 posições em
48 grupos. Uma transformação hb_i18n_gettext_noop observada diretamente,
sem despacho do nó reduzido. Três pares argumento/push corretos, inclusive
vizinhos. Produtos e streams iguais com e sem os registros adicionais.
Não se observou escolha ambígua. Isso não prova todas as transformações.

## Diagnóstico histórico e compatibilidade

* **test_operational.py:193 · AssertionError.** Após duas ou mais mensagens
  SETTLE, esperava classes > 0 em tgetlist. Observado 0, primeiro elo
  authority.class_registration em queries.query. Bloqueia no mesmo processo
  link de Alert, usos C, mudança de header, histórico e encerramento.
  A continuação isolada exercita os testes posteriores com pré-condições.
* **runtime_link.py:139 · StopIteration.** Após ligação Harbour, uma mensagem
  RESULT em classes.prg, member_candidates vazio e next_candidate_offset
  nulo para limite 1, em vez de pelo menos uma linha com próximo offset 1.
  project.message_rows conserva o seletor. Bloqueia próxima página,
  RESERVED, path, profundidade 105 e observações posteriores naquele
  processo. A continuação separada não prova paginação do catálogo.
* **Origem comum das duas primeiras.** Retirada arquitetural em db51e76cbe
  (80D, C01), corroborada por R2/compare em oito instalações. Na fixture
  a.prg a ABI 9 devolveu quatro classes e a 10 zero. A 15 atual mantém
  zero. Não restaurar class_operands. Manter mensagens com lacuna explícita.
* **Lexical · AssertionError: ('real-gc0', ...)** em cumulative.py:67,
  first == second. Primeira diferença AFILE 57:13. A execução para antes
  de registrar o primeiro par e completar 18 receitas. O diferencial
  independente exige igualdade de status, stdout, stderr e produtos. Nas
  16 válidas, 16 iguais nas ABIs 9–11 e 14 iguais a partir de 12. Duas
  inválidas preservadas. A [matriz](results/abis.json) mantém os alvos e
  deltas integrais. Nenhuma compensação de contagens.

|Sítio gc0|Declaração física|Marco 20 → atual|Testemunho|
|---|---|---|---|
|dirscan 57:13|AFILE 53:10 HB_DOSCAN|ausente → A|ForVar|
|dirscan 91:16|AFILE 83:10 HB_DIRREMOVEALL|ausente → A|ForVar|
|dirscan 121:16|AFILE 115:23 HB_FILEDELETE|ausente → A|ForVar|
|menuto 305:13|AMENUITEM 303:10 HITTEST|ausente → A|ForVar|
|menuto 310:17|AMENUITEM 303:10 HITTEST|U → A|check-method|

ForVar foi instrumentado em 427023f715, ABI 12. A ação já chamava
hb_compExprNewVarRef. O último caso observa a alteração de ExprType por
hb_compCheckMethod em harbour.y:2903. Marca introduzida em 955080634e,
observada com sucesso na ABI 14 de 303b634bfa. Sem marca, observer.c
reduzia a emissão A para U. As quatro adições preservam os demais fatos
na projeção e a troca mantém o alvo. A indica referência nativa, sem
dedução de leitura, escrita ou execução. Ganho legítimo de precisão, com
quebra da igualdade antiga. Consumidores de references e prévia devem
reter ABI, geração e papel. Para igualdade histórica usar o produtor da
época. Não filtrar A nem converter A em U no produto atual.

### GetReadVar

E. Adoção ainda espera uma associação HBGetList com implementação 755.
A consulta retorna zero e authority.class_registration. Reexecutado o
ensaio estático 80I. Em -w1 há emissão de HBGETLIST_GETREADVAR sem evento
member. Em -w3 hb_compMethodAdd liga HBGETLIST e GETREADVAR à declaração
89. O PPO mostra a referência de função no envio AddMethod, chamada
na 750 e função na 755. O controle echo.prg tem uma função homônima,
uma mensagem e outra classe. Preservou função e envio sem inferir classe.

I. AddMethod em src/rtl/tclass.prg:385 acrescenta uma entrada a aMethods.
Create percorre a coleção em 238 e envia classe, seletor e função a
__clsAddMsg, implementado em src/vm/classes.c:3300. Falta o vínculo nativo
da ocorrência de registro com o receptor, entrada de classe e símbolo de
implementação no produto efetivo. Uma declaração em outro perfil, uma
expansão ou o nome emitido não preenchem esse elo. Mesmo registro
observado não prova despacho de uma mensagem específica.

## Desafios posteriores ao congelamento

E. Kite e Lagoon em 0f575f2a83 e no produto final. Três chamadas com
associação, inclusive aninhada e argumentos invertidos, mais uma externa
recusada por provider-selection. Em browse.prg:356:15 o primeiro ensaio
esperava 385 e obteve apenas 382. Inspeção de ExitKey revelou quatro
retornos. Os dois pontos oficiais de decisão em complex.c não forneciam
localização de IIF ao overlay. Sem site e sem nó prévio, hbci_node não
registrava o retorno. O overlay agora transporta o token após a decisão.
No produto final, ExitKey linha 371, formal LAPPEND, receptor NKEY,
retornos 377, 379, 382, 385. CLI e reader concordaram nas cinco consultas.
Nenhuma afirmação sobre qual caminho executa.

E. Após 498678e224, Olive e Peach confirmaram os dois caminhos IF e IIF,
duas posições e dois IDs com detalhes, oito cortes recusados. Em dois
sítios reais inéditos de teditor.prg, TabCount tem identidades distintas,
mesmo provedor 757, formais NTABWIDTH e NCOL e retorno 758. Uma associação
completa em duas. Em 482:45 é argumento de Space. Em 444:32 esperava-se
right, mas faltou consumer-expression nas duas instalações S1 e S2.
O operando está dentro do argumento de envio a Goto. hbci_operands é
chamado para soma em atribuição, retorno ou argumento de chamada direta.
Esse envio não tem a mesma testemunha. Falha de cobertura mantida, guarda
recusa o ID. Total real final 2/3 com as pontas pedidas.

## Regressões, custos e continuidade

E. Instalação e distribuição, 24 mutações, reversão, R1 69 códigos,
11 pares de prévia e duas versões de R2. N1 8/8 por nível 1 e 3.
N2B 21 recusas, N2C 12 atuais e duas históricas. N3 e N4 preservam
savebuff 6/18, adir 18/83, readkey 1/15 e alert 16/94. Os 41 alvos e
210 intervalos são comparados com o registro N3, exceto streams. N4
local, cortes de relações e quatro planos multiunidade com 3/4/2/2
unidades. Nenhum candidato promovido. Na continuação isolada M19 62,
RTL 74 e Core 112, cinco mutações de traço recusadas, 74 descritores,
301 descobertos, 226 elegíveis aceitos e 75 excluídos pela receita.
Não contar a continuação como sucesso da suíte original.

E. [Medições](results/cost.json) em 25 alvos, três rodadas por versão,
75 amostras por versão. Medianas S2 em ms, oficial 1,141, desligado
1,074, ligado 1,446, prévia 68,901, stream 58.294 bytes. ABI 14
respectivamente 1,167, 1,090, 1,387, 64,327 e 50.271 bytes. Custos
de CLI em results/s2.txt incluem processo novo. Carga concorrente,
sem orçamento nem alegação de ganho.

Incidentes de ensaio. O primeiro cliente usou estado dentro do projeto,
recusado antes de indexar. Repetido fora. Uma repetição da sonda encontrou
diretório de saída existente e passou a criar diretório privado por
invocação. A campanha foi executada por componentes no mesmo checkout.
Os custos e IDs são locais. O lançador agrega esses componentes.

**Decisão.** A guarda é utilizável no recorte estrutural sob produtor e
estado confiáveis. Permanecem a fronteira de autenticidade, retorno de
expressões sem sítio, envio, registro, seleção entre unidades e definições
alcançáveis. Há base para propor investigação restrita de classes em N5
somente para descobrir testemunhas de registro, com controles homônimos
e separação por perfil e produto. Não há base para certificar despacho
ou inferir classe. N5, 91–95, escrita e propagação continuam suspensos.
