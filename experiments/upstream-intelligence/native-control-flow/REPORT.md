# N8 · Caminhos até chamadas e retornos

**O RETURN da linha 140 encerra aquele caminho.** A entrada de
Main_HVM na 147 pertence ao outro braço. Em ExitKey, K_DOWN e K_UP
convergem no RETURN 382. Os casos K_PGDN e K_PGUP têm saídas próprias.

[Mandato](SPEC.md) · [critérios congelados](CRITERIA.md) ·
[decisões](DECISIONS.md) · [inventário e matriz](INVENTORY.md) ·
[instalação e uso](../hbci/FLOW.md) · [reserva](RESERVE.md).

Base 895acf3cd18d1798f84ee7a2af1a6dc45fafce42.
Produto 66b12ade04d1bb9c5cb6859acf31632c4a83d8bd.
O pacote preserva ABI 16 e adiciona os contratos hbci.flow 1,
F1 privado e archive-decimal/1. Não houve execução dos aplicativos.

## O que foi observado

Os números após PC são posições em bytes na fotografia anterior a
hb_compOptimizePCode. As linhas são marcas lógicas. Ver os três grafos
em [graphs.jsonl](graphs.jsonl). Cada bloco registra início, linha ou
null, último PC, terminal e lista ordenada de handler, pedido, alvo.
Os IDs de geração são os da amostra e mudam em outra instalação.

### utils/hbtest/hbtest.hbp original

No HBP, o evento 1 forneceu -n2 -q0 -w3 -es2 -kmo e o include
do Core. Configuração efetiva [0,2,0,811], regras embutidas, sem
defines adicionais. O módulo principal abriu também rt_main.ch,
error.ch, fileio.ch, rt_vars.ch, hbver.ch e rt_init.ch. Na inspeção
dos condicionais PP 157–172 e nas marcas emitidas observam-se 159
e 169–171. Não há uma alternativa de runtime para o #ifdef da 162.

```text
116 → [117] → 118 → 119 → [120] → 121 → 122 → [123] → 124
                                                       ↓
131 (ajuda, expressão 126–131) → cinco atalhos → teste PC 339
                                                  ├─ N → 139 → 140 fim
                                                  └─ A → 141 → 145 → 147 → … → 179 fim
```

Colchetes indicam atribuições opcionais. Os três IF iniciais têm
reconvergência. No fonte, os testes de ajuda com Lower usam /?, /h,
-?, -h, -help e --help. A lista vem de inspeção. A prova estrutural
mostra pedidos hb_p_jumptruefar nos PCs 233, 253, 273, 293 e 316
para 339, com alternativa de prosseguir na expressão. O último
operando também chega a 339. O handler hb_p_jumpfalsefar pede 656
ou 343. A marca de OutStd é 139, fim da instrução multilinha
iniciada na 133. PC 648–651 contém a marca 140 e o terminal nativo.
Esse terminal não tem sucessor normal. PC 659–686, marca 145,
prossegue para 688, marca 147. A relação pressupõe retorno normal
da operação anterior. Nenhum argumento, efeito ou execução é inferido.

### src/rtl/browse.prg

Configuração [0,1,0,811], include do Core, box.ch, inkey.ch e
setcurs.ch. make.py conferiu o Makefile e executou apenas o alvo
browse.c em diretório privado. Debug habilitado gerou os mesmos
44.970 bytes e SHA-256 da coleta. O padrão com -l produziu 40.801
bytes. A consulta usa a forma com marcas e caminho normalizado
[medidos](make.jsonl), sem transportar PCs ao outro produto.

|Pedido em PC 87, hb_p_switch|Primeira marca e continuação|Terminal em bloco iniciado no PC|
|---|---|---|
|A 16|376 K_PGDN → 377 IIF|36|
|A 38|378 K_PGUP → 379 IIF|58|
|A 60|380 K_DOWN → 381 → 382|66|
|A 63|381 K_UP → 382|66|
|N 126|383 → 385 OR e IIF|168|

A marca 375 entra no bloco que salta para o seletor. São cinco
destinos iniciais distintos. O compartilhamento aparece ao seguir as
arestas. Cada IIF tem alternativas que chegam a uma mesma saída
local. S2 já listava quatro retornos para a chamada de 356:15. A
partição acima vem da emissão do SWITCH. Os nomes das teclas vêm
da inspeção do fonte, sem decodificar constantes na ferramenta.

Em Skipped, 422 volta a 412 e 430 volta a 425. EXIT 420 vai a
423 e EXIT 428 a 431. Ambos prosseguem por 432–433 até 435.
Em Browse, o bloco da 84 pertence a outro buffer. O corpo criado
na expressão 323–324 tem uma bifurcação própria. Não se infere
quando Eval ou qualquer chamada o executaria.

## Denominadores

[Dados do painel](flow.jsonl) e [censo](census.jsonl). Em cada
unidade do painel, check.py confronta todos os sucessores com seus
predecessores, destinos e escopos. As contagens são do percurso
publicado. Uma decisão tem mais de um sucessor entre blocos.
Não há denominador independente de todas as decisões no fonte,
de combinações viáveis ou de transferências excepcionais.

|Conjunto|Escopos|Decisões|Arestas|Cortes|
|---|---:|---:|---:|---:|
|HBP original, 13/13 PRGs em replays individuais|5253|217|7175|38|
|Somente hbtest.prg, já incluído|27|100|549|4|
|RTL individual browse.prg|10|68|422|0|
|RTL individual tlabel.prg|12|35|263|4|
|tests/while.prg, receita privada|2|1|6|0|
|tests/ifelse.prg, receita privada|3|5|26|0|
|tests/fornext.prg, receita privada|2|4|35|0|
|tests/switch.prg, receita privada|2|6|116|0|

No HBP, 5.128 buffers anônimos, 13 de módulo e 112 outros, inclusive
rotinas geradas. O arquivo C do HBP fica fora do fluxo Harbour.
Nas quatro rotinas primárias investigadas, 4/4 com grafo, 54 decisões
e 352 arestas verificadas estruturalmente. Main 9/49, ExitKey 5/27,
Skipped 10/39 e Browse 30/237. A comparação manual de destinos
cobre o gabarito selecionado, não cada aresta do censo.

## Contraprovas e reservas

* Ao trocar duas propostas do SWITCH sem alterar contagens no segundo
  canal, a consulta recusou a divergência. A retirada do arquivo F1
  preservando ABI 16 impediu a resposta. Um erro sistemático idêntico
  nas duas coletas não seria detectado por essa comparação.
* Trocar CH recusou o ID anterior, manteve o terminal na nova coleta.
  Outro perfil recusou os dois IDs centrais. Posição e ID deram a
  mesma página via CLI e hb_processRun nas duas unidades.
* Em tlabel.prg 158–185, a consulta retém a fronteira e os blocos
  independentes de RECOVER. Nenhuma travessia certificada da sequência.
* [Derivado de hbtest](profiles.jsonl). Com braço PP desligado, zero
  decisões e uma saída. Com condição de runtime, uma decisão e duas
  saídas nas duas fases. Com .T., a primeira fotografia ainda tem
  uma decisão e duas saídas e a segunda tem zero e uma. É um
  contraexemplo ao uso do grafo inicial como prova de execução.
* Reserva inicial em tests/while.prg, 7 → 8 → 7 ou 7 → 9 → 11.
  Em ifelse.prg, 16 → 17 ou 19, 19 → 20 ou 22, 22 → 23 ou 25,
  25 → 26 ou 29. As cinco alternativas passam por 30 → 32 → 34.
  Main tem ciclo separado e terminal 12.
* Após recongelar, fornext.prg manteve os quatro ciclos com corpos
  15, 21, 27, 33 e saídas rumo a 18, 24, 30, 36. Não se usa o
  sentido do STEP para descartar 33. Em switch.prg 26 leva a 27,
  30 ou 32. EXIT 29 salta a 32. Em 36 os destinos são 37, 39 e
  41 e 38 prossegue para 39. As reservas iniciais passaram de novo.

## Inteiros de S4

Em proof.json e na consulta instalada de OutStd, member.tag e
anchor.size contêm 1903967291919501696. Python e o controle binário
independente de panel.py preservam o inteiro. Node 24 lê ambos como
Number cujo BigInt é 1903967291919501824. JSON.stringify grava
1903967291919501800. O vizinho 1903967291919501697 colide.
A primeira versão do adaptador não protegia os candidatos repetidos.
A guarda recusou a volta. Após a correção, o transporte decimal
passou por JSON.parse/stringify e hb_jsonDecode/Encode, inclusive
o par adjacente como strings. A guarda original repetiu a consulta e
recusou a alteração dos dois campos. Nenhum artefato S4 foi reescrito.

## Custo e paridade

Amostras sem aquecimento controlado em máquina compartilhada.
[Paridade](parity.jsonl), ordem oficial, desligado, ligado. Produtos,
status e bytes dos canais de diagnóstico iguais nos quatro ensaios.
O controle de aviso teve status 0 e o inválido 1. Não se lê o texto
para decidir sucesso ou semântica. Compilação ligada em 11,14 ms no
hbtest e 7,62 ms em browse. A consulta completa, com quatro
compilações e validação, levou 351 e 242 ms respectivamente. O
censo de 13 PRGs consumiu 14,25 s somando as consultas. Sem
otimização, nenhuma garantia de latência.

## Regressão

Campanha em 2821dffa770ee0449c8f96ccac9bb5677fb0903f, com o
mesmo pacote congelado. No prefixo limpo, release
be2dae8ee0b7290c1d5bb998, referência externa verificada antes e
depois, 67 arquivos. O verificador da árvore revisou 59 arquivos de
runtime e 17 grupos históricos. Onze desvios do ensaio S2 recusados.

* S4 no pacote atual, hbtest 421 slots, 38 diretos, 271 de archive
  e 112 sem prova. OutStd em console.o. hbpptest original, 14 slots,
  10 de archive e quatro sem prova. __PP_INIT em pplib.o. Consulta
  adicional de fluxo nesse HBP, um PRG, cinco escopos incluindo o
  módulo, quatro decisões e 882 arestas. Não executar os textos do
  pré-processador presentes como dados.
* No HBP privado RTL6 de S4, três unidades, 22/31 slots de archive.
  A atualização independente reutilizou duas unidades, marcou a
  anterior como stale e trocou o ID. No controle S3 sem archive as
  chamadas de alert e adir permaneceram unknown. Quatro vetos HBC.
  Intervenção em archive, homônimos, thin, arquivo inválido e GC
  reensaiados. As sete variantes de apresentação preservaram a
  assinatura. Os testes de perda e restauração mantiveram as lacunas.
* N5 challenge e fresh S2 sem ampliar a autoridade. N4 3/4/2/2,
  N3 41 alvos e 210 intervalos. O painel do produto atual roda
  junto da regressão dos pacotes históricos montados em leitura.
* Um ensaio preliminar do histórico falhou com ptrace bloqueado
  pelo sandbox. O ensaio de paridade inicial deixou quatro saídas
  PPO/PPT ao lado dos PRGs e a guarda da árvore as recusou. Movidas
  para /tmp e corrigido o argumento de destino. Repetição com ptrace
  disponível e receitas em isolamento de rede, sem relaxar as guardas.
* Resultado literal de regression.sh check e regression.sh all,
  status 0 em ambos. A saída inclui
  `S3 N3 41/210, N4 3/4/2/2, N5 e fresh S2` e
  `authority-reviewed 6c6c01c3e2669066a2fa3baca60e7921c45e1e2a 59 runtime files 17 historical rules`.
  O comparador S4 aplicado aos resultados novos produziu arquivo
  idêntico a [regression.json](../s4-archive-evidence/regression.json).
  Na carga histórica, 74 projetos, 301 descobertos, 226 aceitos,
  75 excluídos, adoção 11/12 sem registro provado de GetReadVar.
  Permanecem test_operational.py 193 (classes, AssertionError),
  runtime_link.py 139 (RESULT, StopIteration) e real-gc0
  (AFILE, AssertionError), além da divergência de menuto-reservado.
  O sucesso do protocolo cumulativo não corrige essas falhas.

## Reprodução

Para instalar e consultar por posição, ID e cliente Harbour, siga o
[guia](../hbci/FLOW.md). Com o prefixo verificado e cli definido,
na raiz use

```bash
unshare -Urn "$cli" flow utils/hbtest/hbtest.prg --include include --hbp utils/hbtest/hbtest.hbp --at 140
unshare -Urn "$cli" flow src/rtl/browse.prg --include include --at 375
```

Para repetir a campanha, usar Bash, Linux, os requisitos acumulados
de [S4](../s4-archive-evidence/REPORT.md), Node, namespaces de usuário,
rede e montagem, Bubblewrap e strace com ptrace disponível. Não mexer
na árvore durante a execução. Para repetir só o painel corrente trocar
all por new no script N8.

```bash
set -euo pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1
E=experiments/upstream-intelligence
H=$E/hbci
N=$E/native-control-flow
bash "$H/regression.sh" check
bash "$N/reproduce.sh" all
```

O comando de campanha é também o destino de bash "$H/regression.sh"
all. Para os complementos, definir d como o diretório hbci-n8 da
execução. Para n7 e n6 usar as pastas da mesma campanha anunciadas
sucessivamente no history.log e nos prior.log de S4, S3 e N7.
Os arquivos JSONL publicados registram amostras. Não são entradas
do produto. Tempos e identidades podem variar.

```bash
export TMPDIR=$d HOME=$d
unshare -Urn python3 -B "$N/census.py" "$d/p"
unshare -Urn python3 -B "$N/graphs.py" "$d/p"
unshare -Urn python3 -B "$N/make.py" "$d"
unshare -Urn python3 -B "$N/profiles.py" "$d"
unshare -Urn bash "$N/decimal.sh" "$d"
unshare -Urn "$d/p/bin/hbci" flow tests/hbpp/hbpptest.prg --hbp tests/hbpp/hbpptest.hbp --include include --all
S=$E/s4-archive-evidence
unshare -Urn python3 -B "$S/intervention.py" "$d"
unshare -Urn python3 -B "$S/extra.py" "$d/p"
unshare -Urn python3 -B "$S/update.py" "$d/p"
unshare -Urn bash "$E/s3-native-evidence/archives.sh" "$d/p" "$n6"
python3 -B "$S/compare.py" "$d" "$n7" "$n6"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
```

## Limites

A cobertura é parcial. Preservar a distinção entre proposta nativa,
possibilidade conservadora e ocorrência observada. Sem contratos,
inferência, análise de valores, efeitos, despacho certificado, edição,
N9 ou 91–95. Não se obteve medida de completude do fluxo de exceções
ou do programa em execução.
