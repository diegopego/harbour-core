# N7 · Duas chamadas em uma construção

No HBP de três PRGs, a chamada em Main levou à definição física de
MyFunc. A listagem pelo ID dessa definição devolveu a chamada de
MyFunc1 e a segunda definição. O mesmo recibo sustentou as duas
consultas. O resultado é estrutural. Não há observação de execução,
transferência de valor, instalação ou despacho da VM.

|Pergunta|Veredicto no recorte GNU Linux x86-64|
|---|---|
|Construção única|Sim. Uma execução de hbmk2 e uma de ld com os três objetos, mapa e produto conferidos externamente|
|Provedor estático|2/2 no exemplo original. A seleção permanece separada de ofertas e candidatos|
|Origem PRG|2/2 por tabela e escopo do objeto selecionado. Lacuna preservada em archive e expansão indireta|
|Escopo do segundo sítio|Sim. Mesmo proprietário de emissão da definição no mesmo PRG, geração e sessão|
|Navegação instalada|Sim. Posição, ID da expressão contextualizada e ID do corpo, CLI e cliente Harbour|
|Uso real|Parcial. Dois elos entre três fontes da RTL em receita privada. Nenhum dos dois HBP originais examinados admitiu a coleta final|

[Guia executável](../hbci/SINGLE-BUILD.md) · [Pergunta neutra](PROMPT.md) ·
[Critérios](CRITERIA.md) · [Decisões](DECISIONS.md) ·
[Prova do exemplo](proof.json) · [Amostras](results.jsonl) ·
[Regressão](regression.json)

## N7.1 e N7.2 · Onde a construção faz diferença

Base a7b86aac982651b7418cf58dd97a6413caea2c49. A primeira tentativa
na versão instalada de N6 está em CRITERIA, antes dos gabaritos.
A segunda unidade era aceita no índice e ausente na consulta do produto.
O teste de usuário e o guia foram executados pelo mesmo operador.
Descoberta por uma sessão independente continua pendente.

No primeiro build da repetição integral em b1c57ff50ba2fbbe264d82f5d89a011f1dfd0976,
ID 0c36ce19d4662df0e2beb45bfbca35e62019d5dec2b621b00734f93d7658119c,
strace observou hbmk2 PID 519103 e ld PID 519167. O controle envolve
somente build-product. Não inclui a preparação de bibliotecas N6, a
instalação ou a compilação do cliente. O C de cada geração foi recompilado
com -c para confronto. Não houve outro link do programa nesse comando.

|Ocorrência|Seleção do consumidor|Objeto definido e declaração|ID local do escopo|
|---|---|---|---|
|main.prg 3:15|geração 2, e41, slot 1, byte 48|middle.o, middle.prg 1:10|geração 3, s19|
|middle.prg 2:15|geração 3, e33, slot 1, byte 48|leaf.o, leaf.prg 1:10|geração 1, s19|

Os dois 19 têm domínios diferentes. O objeto que fornece a primeira
definição é o consumidor da segunda. proof.json conserva as receitas,
sessões, símbolos, relocações, endereços e trechos do mapa e trace.
$BUILD e $TMP substituem diretórios descartáveis. O ID de destino da
primeira linha coincide com o ID do escopo de emissão da segunda.
A tabela de leaf usa seção diferente. Não se deduziu offset por ordem
das funções. nm e objdump confrontaram o símbolo global e os dois
extremos de cada relocação com os artefatos reais.

## N7.3 e N7.4 · Controles e correção

HBCI 0.16.2, ABI 16, produto final
**4c442d5b5ea96a848469bc2c0d08bb9166546660**. Prefixo limpo verificado,
release local 3bfdd26e0f0724c772780aec, 56 arquivos. O exemplo do guia
também passou em prefixo separado com comparação byte a byte da CLI e
do cliente. Nenhuma regra nova de Harbour, hbmk2 ou ld. A versão do
contrato não identifica o produtor.

* No primeiro candidato c14140266eeff2a8af0e68f97c2956ddb3c738b7,
  ridge e river passaram, mas uma sondagem adicional com duas chamadas
  de Finish mostrou que a expressão no bloco era criada na função 18 e
  emitida no bloco 33. Filtrar por criação atribuía ambas ao corpo
  direto. Corrigido e recongelado. A listagem exige proprietário
  único das seleções. As consultas por posição preservam a criação.
* A comparação de duas construções do snapshot e de outro HBP com
  perfil e diretório próprios usou o mesmo caminho absoluto em sequência.
  Inspeção de src/compiler/genc.c, hb_writeEndInit, mostrou por que
  trocar o caminho de origem pode alterar o ELF. O segundo projeto
  acrescenta -q0. Três IDs distintos, mesmo SHA-256 do ELF
  a95b01dcff6d919858690c97fbcb0a63903d54fbb68c2c5c394a3e12050354ae.
  A árvore inicial foi recolocada e as duas páginas foram recuperadas.
* Trocar o mapa, retirar main.o, substituir middle.o ou retirar leaf.o
  torna o recibo inteiro stale porque os três objetos e o mapa pertencem
  ao mesmo conjunto de entradas. Quatro trocas de payload sem trocar o
  ID falharam. IDs de sítio e de escopo de outro build foram recusados.
  Quatro recibos contrafactuais com novos IDs suprimiram separadamente
  seleção e linha da tabela provedora de cada elo. O outro elo continuou
  provado. Sem seleção restou unknown mesmo com candidato. Sem tabela
  provedora restou link-proven com origem nula. Doze restaurações
  verificadas. Não são doze construções.
* Na variante, o homônimo e Absent em unused.prg ficaram fora do HBP.
  Other não entrou na listagem de MyFunc. Duas chamadas vizinhas
  compartilharam slot com IDs distintos, e F ficou sem invocação.
  Mudar apenas switch.ch incluído por route.ch invalidou o estado.
  Após update e nova ligação o primeiro objeto permaneceu idêntico
  e o segundo trecho mudou para Alternate. A definição por macro no
  ensaio expanded preservou o link sem coordenada direta. Escrever
  a definição diretamente e reconstruir recuperou a origem.
* A colisão entre one/z.prg e two/z.prg foi recusada antes de usar um
  único C para duas unidades. Quatro perturbações depois da saída real
  de hbmk2 retiraram fase, referência, definição ou cabeçalho do mapa.
  Cada uma impediu criar recibo. Somente as fixtures aprovadas das suítes
  históricas e clientes foram executados. Nenhum produto N7 foi iniciado.

## N7.5 · Core

Dois descritores originais, zero aptos para a ligação observada. Em
tests/multifnc, a linha 2 solicita --allow-multiple-definition, fora
do subconjunto revisto. A recusa é do projeto, 3 descobertos, 3
excluídos, zero tentados. Contar apenas recusas de unidade daria uma
impressão errada. Em utils/hbtest, Main chama Main_HVM em 147:4.
A indexação aceitou 13/13 PRGs. rt_miscc.c torna o plano misto e a
consulta de produto fica bloqueada antes de qualquer seleção.
core.sh repete o diagnóstico com start.prg e helper.c sem
dependências. Nenhum dos dois produtos foi iniciado.

Separadamente, em um HBP privado com driver vazio e cópias idênticas
de três PRGs da RTL, 4/4 unidades aceitas, zero excluídas e duas
definições comprovadas. Browse em browse.prg 82:12 chama TBrowseDB,
definida em browdb.prg 47:10. O corpo identificado contém em 49:21
a chamada de TBrowseNew, definida em tbrowse.prg 301:10. A prova
vale para esta construção hbmk2. A distribuição Make do Core não
foi reconstruída nem analisada como se fosse essa ligação.

## Reprodução

Core compilado, histórico Git completo, dependências do [guia](../hbci/SINGLE-BUILD.md)
e das [suítes N6](../native-product-provider/REPORT.md), inclusive
unshare, bwrap, GDB, ptrace, strace, prlimit, nm, objdump e objcopy.
Use bash na raiz estável, referência Git externa e ferramentas confiáveis.
Sem rede nos ensaios. Não altere checkout, índice ou HEAD durante a campanha.

```bash
E=experiments/upstream-intelligence
H=$E/hbci
L=$E/native-single-build
git diff --exit-code "$(cat "$L/PRODUCT")" HEAD -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
bash "$H/regression.sh" all
# Entrada equivalente
# bash "$L/reproduce.sh" all
# Somente o novo painel
# bash "$L/reproduce.sh" new
```

O lançador imprime o diretório privado. Lá, single.jsonl contém os
resultados N7, os arquivos .exec registram os comandos, e prior.log
indica a pasta da campanha anterior com results.jsonl, campaign.log,
summary e full. A montagem histórica só oculta laboratórios posteriores
no teste isolado. A guarda atual lê a árvore completa com as exclusões
documentadas em AUTHORITY. Verifique separadamente os veredictos
históricos mesmo quando o lançador terminar com sucesso.

## Incidentes

O sandbox inicial impediu PTRACE_TRACEME e a execução controlada no GDB.
A primeira campanha histórica terminou com erro. Repeti com permissão
de rastrear e namespace de rede isolado. Um ensaio de strace com
--seccomp-bpf excedeu os 120 s do hbmk2. Mantive o timeout, retirei
essa opção e limitei descritores do comando rastreado com prlimit
a 1024. Não atribuí causa única à demora. Na campanha final o limite
flexível externo era 4096. Houve ajustes no laboratório para ler erros
da CLI em stderr, reconhecer recusa de projeto em summary e perturbar
os dois canais do trace. Todas essas tentativas ficaram em /tmp.
O defeito do bloco exigiu correção no produto e novos desafios.

Uma alteração local em AGENTS.md durante a campanha interrompeu a
parte histórica pela guarda de árvore. O painel N7 já havia terminado.
Após autorização, guardei a cópia privada e retirei somente o acréscimo.
Repeti check e all desde o início. As medições publicadas correspondem
à repetição integral.
Na retomada, o identificador do processo já havia expirado. Os logs
chegaram ao resumo S2 e à guarda final. Conferi os resultados de cada
painel e repeti a guarda, sem recuperar o código de saída do lançador.

## Desafios e custo da campanha final

Os dois projetos depois do novo SHA são oak e dune, com gabarito
explícito em check.py. Em oak, 5/5 sítios, dois chamadores de Lake e
uma chamada no bloco. Criação 18, emissão 33, pai 18. O corpo de Dew
lista somente a chamada direta. O ID do bloco lista a outra. Em dune,
3/3, o percurso manual Pine → Tide → Pine recupera o ID inicial.
Também repetidos os primeiros desafios ridge (4/4) e river (3/3).
Não se deduziu alcance por existência no corpo.

As 12 construções medidas registraram 12 execuções de ld, uma por
execução de build-product, com 37 participações de unidades.
O custo inclui strace e concorrência com a regressão. Tempos de
3.690 a 19.326 ms e 1.869.837 a 9.557.695 bytes nos diretórios do
produto. As 29 consultas positivas por posição custaram de 108,1 a 333,1 ms e devolveram entre 7.987 e 38.813 bytes após reserialização.
Em results.jsonl cada linha de construção precede seus sítios.
Em units a tripla é tempo parcial de controle em ms, bytes do objeto,
bytes do JSON reserializado da unidade. Inclui a recompilação e
conferências individuais. Não rateia o tempo comum do hbmk2 e do ld.

|Primeiro build, 7.225 ms|Controle em ms|Objeto em bytes|JSON em bytes|
|---|---:|---:|---:|
|main.o|1.514,10|3.272|6.019|
|middle.o|1.205,36|3.136|4.129|
|leaf.o|1.257,20|2.856|2.320|

Os dois sítios desse build responderam em 149,7 e 126,1 ms.
O build da RTL levou 19.326 ms. Não há estimativa de ganho ou
generalização para outras receitas.

## Regressão cumulativa

O lançador preserva as asserções antigas. O resultado global continua
**parcial**. A saída literal da suíte de resumo foi

> Parcial. Falhas históricas em operacional, runtime_link e real-gc0. Adoção 11/12.

* N6, 12 consultas positivas, incluindo three em duas construções,
  pair nas duas ordens e duas chamadas RTL, 20 cortes e 20 restaurações.
  Em weak, strong.o para Atlas. Dynamic ficou em static-link-proof.
  Twins manteve ELF igual com duas escolhas distintas. Preservada a
  comparação opaca de .rodata nos três pares.
* N5, três alvos em cada um dos dois perfis de tgetlist, Settle 656, Reader 234,
  GetReadVar 755. Declarações só em -w3. Oito cortes e 22 rejeições
  de paridade. A instalação de GetReadVar permanece a lacuna de adoção.
* S1, 11 desvios recusados. S2, 7 aceites, 40 recusas, verificação
  adicional das sete páginas antigas. N4 com 3/4/2/2 unidades e
  controle de listas e reuso. N3 preservou 41 alvos e 210 intervalos
  de prévia. N2B manteve 21 recusas, N2C 12 atuais e duas históricas.
  N1 trouxe 8/8 em cada perfil. A continuação preservou 18 receitas,
  M19 62, RTL 74, Core 112. Nos 74 projetos contrib, 301 descobertas,
  75 exclusões e 226/226 elegíveis aceitas.
* Falhas estritas reproduzidas em test_operational.py:193
  (AssertionError), runtime_link.py:139 (StopIteration) e cumulative.py:67
  (AssertionError em real-gc0). A continuação isolada ainda registra
  três adições em dirscan, uma adição e uma troca U para A em menuto.
  Os detalhes e veredictos literais estão em regression.json.

## Riscos transferidos e continuidade

A consulta usa arquivos e ferramentas locais confiáveis e estáveis.
Recibos detectam divergências e não autenticam o construtor. Uma troca
coordenada de produtor, arquivos e referência ou alteração transitória
restaurada pode escapar. O recibo não cobre todas as bibliotecas e
dependências ambientais do sistema. Os formatos GNU admitidos são
restritos. A origem de membro de archive sem testemunha própria
continua desconhecida. A lista de sítios de corpo é parcial quando a
seleção foi eliminada, é ambígua ou pertence a um bloco.

Manter a ação explícita, o modo de uma unidade e a reversão por
prefixo e estado separados. A capacidade nova termina na navegação
estrutural. Qualquer expansão de receitas ou de origens de provedores
precisa de evidência adicional e de revisão de autoridade. Permanecem
suspensos certificação de despacho, inferência, fluxo de valores,
contratos, edição e os experimentos 91–95. N8 não foi iniciado.
