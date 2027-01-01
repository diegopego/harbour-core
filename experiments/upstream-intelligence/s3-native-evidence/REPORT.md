# S3 · Destino de Main_HVM no hbtest original

Em [hbtest.prg, linha 147, coluna 4](../../../utils/hbtest/hbtest.prg#L147),
a chamada de Main_HVM em Main referencia **HB_FUN_MAIN_HVM**.
Na construção observada de [hbtest.hbp](../../../utils/hbtest/hbtest.hbp)
o provedor foi **rt_hvm.o** e a origem física comprovada foi
[rt_hvm.prg, linha 52, coluna 11](../../../utils/hbtest/rt_hvm.prg#L52).
A prova termina no link estático dessa referência. O despacho posterior
da VM e a execução permanecem desconhecidos. Nenhum aplicativo do Core
foi iniciado.

Base 3ce0d3c752bbb3dfa94039ce45380ab3e90794b1.
Produto congelado **c60de451e96c9f3be2c8a35d7c6fc4bdd0d91b07**,
HBCI 0.17.0, ABI 16. O SHA final de publicação é conferido fora do
próprio commit. [Mandato](SPEC.md) · [Critérios](CRITERIA.md) ·
[Inventário](INVENTORY.md) · [Decisões](DECISIONS.md) ·
[Guia instalado](../hbci/NATIVE-EVIDENCE.md) · [Pergunta](PROMPT.md).

## Veredictos independentes

|Etapa|Resultado observado|Limite|
|---|---|---|
|S3.1|Mapeamento da cadeia e reprodução N7 nos dois originais obrigatórios|Descoberta passiva não resolve receitas|
|S3.2|No caminho v3 demonstrado, a decisão e os vetos dispensam interpretação de mensagens humanas|Planos antigos ainda existem para exploração. Dependências estruturadas e confiança local permanecem|
|S3.3|Navegação instalada do HBP misto à definição, por posição e ID, guarda e cliente. Controle com hbmk2 normal|1 de 4 HBP originais atingiu seleção. Escopo GNU Linux x86-64 PIE|
|S3.4|Cinco perturbações isoladas conservaram a projeção. Cortes perderam o elo ou invalidaram a construção|Reserva HBX recusada. Sem generalização positiva a bibliotecas|
|S3.5|Campanha atual e reprodução histórica com veredicto funcional parcial|Três falhas estritas herdadas. Adoção 11/12|

## A prova do primeiro elo

A [amostra compacta](proof.json) e os [testes do projeto](real.jsonl)
usam o build d137c82c4a38a65137addffeb4d464d6952f6bbda9b5516b99bda8bf8616118d.
O caminho temporário foi abreviado. Os IDs mudam em nova coleta.

1. O job integrado emitiu 13 entradas PRG e, separadamente, rt_miscc.c.
   Argumentos efetivos comuns nessa tarefa incluíram -n2, -q0, -w3,
   -es2, -kmo e o include do Core. Foram aceitas 13 gerações, 59
   dependências, oito CH físicos e 46 participações de CH. O compilador
   observou e1319, proprietário de emissão 1117, seleção C do símbolo
   1320 no offset 691. Esses números só valem na sessão do consumidor.
2. O controle original e a execução instrumentada invocaram GCC sobre
   15 fontes C. Treze gerados, o C original e o auxiliar de entrada
   gerado pelo hbmk2. Os 15 objetos antes da marcação coincidiram com
   o controle. Os 13 objetos de replay das gerações também coincidiram.
   O vetor de ligação e o depfile de ld incluem rt_miscc.o. Na amostra,
   os marcadores desse objeto coincidiram com HB_FUN_R_PASSENL em
   0x19730 e HB_FUN_R_PASSENLC em 0x19750. Isso não fornece origem de
   declarações C. O recibo abrangeu 292 caminhos.
3. O tamanho de HB_SYMB medido foi 32 e o campo de ponteiro fica
   no byte 16. O slot 5 identifica o byte 176 da tabela de hbtest.o.
   A relocação absoluta aponta ao símbolo externo. O marcador local
   da tabela foi preservado em 0x1d0020. A relocação relativa do
   PIE em 0x1d00d0 leva a 0x18c30. Coincidem a função global final e
   o marcador acrescentado no offset 64 da seção .text de rt_hvm.o.
   A função ocupa 23 bytes. [oracle.sh](oracle.sh) confrontou estes
   dados com nm e objdump fora da consulta.
4. Na tabela do objeto provedor a própria definição, o vínculo pFunc,
   o dono da tabela, o escopo 235 e a origem física convergem. Consultar
   esse escopo trouxe 457 sítios com o mesmo dono de emissão. Não se
   deduziu execução, passagem a formal, retorno ou alcance de caminhos.
   O total selected=38 da construção conta slots externos selecionados,
   não chamadas, destinos distintos ou cobertura completa.

O ELF marcado tinha 2.132.920 bytes, o controle 2.130.536. A diferença
de 2.384 bytes é compatível com alteração das tabelas de símbolos e
strings. Conferidas as seções alocadas descritas em DECISIONS, com a
exceção explícita da nota de build-id. Não se afirma igualdade dos
arquivos inteiros. O controle foi outra ligação. Os dois links não
foram fundidos para provar seleção.

## HBP originais do checkout

Dos 115 descritores Git fora de experimentos e mapa, 10 estavam sob
3rd e 105 passaram pela descoberta passiva. [census.tsv](census.tsv)
conserva todos, inclusive referências ausentes. Em 29 há pelo menos
duas linhas com .prg. O filtro não reconhece globs, inclusão de projeto
ou condições. Os critérios anteriores à implementação identificam
também esses casos. A amostra dirigida é de quatro descritores. Os
outros 101 não foram submetidos à consulta S3.

D é o número de PRGs vizinhos descobertos pelo perfil, E os elegíveis,
T as tentativas de compilação pelo indexador e I as gerações aceitas.
Todas as quatro receitas passaram por tentativa de index e build-product.
A coluna de controle mostra a construção real em /tmp com hbmk2 normal
mesmo quando o perfil recusou. Não somar esse controle a I.

|HBP|D/E/T/I|Compilado e ligado pelo controle|Consulta v3 e prova|Primeira lacuna|
|---|---|---|---|---|
|utils/hbtest/hbtest.hbp|13/13/13/13|15 objetos, ELF sim|Sim, sítio, objeto, origem e corpo|Despacho em runtime|
|tests/multifnc/multifnc.hbp|3/0/0/0|4 objetos e ELF com a opção original de múltiplas definições|Sem recibo|Revisão de entrada na linha 2, t0 e t1 oferecem p1|
|extras/httpsrv/uhttpd.hbp|9/0/0/0|Quatro PRGs e auxiliar, cinco objetos, link falhou com código 7 do hbmk2|Sem recibo|Linha 3 fora da lista segura. No controle faltaram gtwvt e hbnf. Cinco vizinhos são módulos|
|contrib/hbformat/hbformat.hbp|3/0/0/0|HBX e dois PRGs, libresult.a de 74.938 bytes, sem link de executável|Sem recibo|Após congelamento, aTO_DO continha hbformat.hbx além dos dois PRGs. O terceiro PRG vizinho não faz parte desse vetor|

O teste reservado não motivou modificação de produto. A composição
com HBX e a produção de archive são limites distintos. A aprovação
da revisão do controle de multifnc não afrouxou a lista do produto.
O diagnóstico das bibliotecas ausentes é leitura humana de laboratório.

## Receitas privadas de fontes do Core

|Receita|D/E/T/I|Compilada e ligada|Consulta e resultado|
|---|---|---|---|
|[RTL S3](private.jsonl), driver mínimo e cópias idênticas de browse, browdb e tbrowse|4/4/4/4|Sim|2/2 na mesma construção, 82:12 → 47:10 e 49:21 → 301:10|
|RTL N7 histórico|4/4/4/4|Sim|Os mesmos dois elos pelo método antigo|
|RTL N6, alert e adir mais driver|3/3/3/3|Sim|N6 duas seleções de archive em builds distintos. S3 duas consultas em um build, ambas unknown|

Nenhuma dessas receitas representa a distribuição Make. A falta de
marcadores em membros de archive impede repetir a alegação N6 na
prova nova. Não foi feita uma análise de execução.

No [ensaio complementar](archives.jsonl) S3 preservou a referência
HB_FUN_HB_COLORINDEX no byte 176 em alert.prg 57:21 e
HB_FUN_HB_FNAMESPLIT no 80 em adir.prg 70:4. Ambas indicaram
static-link-proof. A recuperação da escolha de colorind.o e fnsplit.o
exigiria outra testemunha no produtor de archives.

## Sintéticos e adversariais

[Resultados](synthetic.jsonl). Depois dos projetos reais, mixed
reduziu a chamada de hbtest 147 e a definição em rt_hvm 52 com um
C auxiliar como rt_miscc.c linha 49. A variante acrescenta bloco e
CH transitivo para isolar os riscos de escopo e atualização. three
usa o caso exato do laboratório N6. macro isola a escrita indireta
de declaração. Os quatro ensaios mínimos de HBC só verificam o veto.
O complemento também aplicou o perfil S3 aos diretórios efetivamente
gerados pela regressão N6.

|Caso S3|D/E/T/I|Compilou e ligou|Consulta e evidência|
|---|---|---|---|
|mixed|3/3/3/3|Sim|Navegação por corpo direto e bloco 38, pai 23. A troca transitiva de CH alterou o destino da linha 1 para 3|
|macro|2/2/2/2|Sim|Objeto provado sem fonte física para expansão. Declaração direta restaurou posição na linha 2|
|three|3/3/3/3|Sim|Dois elos no mesmo recibo, pai e expressão contextualizados|
|Quatro mínimos HBC|1/0/0/0 cada|Sem build S3|Recusa no protocolo de pacotes|
|pair, weak, dynamic, twins do painel histórico|D de 6, 1, 1 e 2. E/T/I zero|Sem build S3|Mesma recusa HBC, sem avaliar a escolha|

Em mixed, alterações no HBP, no CH e no C retiraram a resposta.
Os bytes restaurados do CH continuaram com outra marca física.
A restauração correta exigiu update e novo build. O teste exige essa
invalidação e verifica novamente a definição. No ensaio de macro a
lacuna parcial não foi convertida em falha global de link.

## Tentativas de refutação

* [Apresentação](presentation.jsonl). Prefixo novo verificado e seis
  estados vazios desde init. Uma execução de referência e cinco
  perturbações separadas. boundary.py substitui os canais depois do
  retorno de subprocess para hbmk2 (3 vezes) e compilador Harbour
  observado (13). noise.sh usa montagem privada para suprimir os
  canais e emitir erro fictício sem mudar o status de GCC (18), ld
  (2) e objcopy (15). A primeira montagem de GCC mudou argv[0] e
  falhou. Corrigida a identidade de invocação com exec -a. Sem alterar
  os argumentos do projeto ou o produto congelado.
* A assinatura normalizada foi
  1f14b13e5d508e6f8d6c17a67efc996ca01c852443f53ca58fb88474c523ced7
  nas seis execuções. Cobre contagens, comando Harbour e C, comandos
  GCC e objetos, dependências associadas, layout, projeção alocada,
  controle, produto, sítio, símbolo, entrada, seleção, posição e
  entrada do provedor, decisão e lacuna. Abrevia prefixo e pasta
  variável. Não compara IDs de sessão, timings, hashes dos wrappers
  nem o recibo inteiro. Mesmo ELF marcado nas seis. A instalação foi
  verificada separadamente. Não se alteraram os canais internos entre
  o compilador integrado e hbmk2. Os leitores de apresentação de
  hbmk, native e paridade de pragma foram substituídos por exceção no
  ensaio. A auditoria de alcance está no inventário.
* [Cortes anteriores à publicação de recibo](cuts.jsonl). Com linhas
  de fase, referência, definição e mapa disponíveis, perder evento,
  versão conhecida, C, comando de link ou depfile impediu publicar.
  Sem ponteiro final ou definição, a página manteve o sítio e o símbolo
  com unknown e static-link-proof. Sem relocação do consumidor,
  external-relocation. Recuperação positiva no fim. Mensagens e mapa
  de contraprova são simulações de laboratório, sem função de oráculo.
* Oito alterações físicas, incluindo objeto trocado e C retirado,
  causaram stale. Nove mudanças no SQL com novo ID, inclusive protocolo,
  geração, receita, impressões digitais, seleção e comandos de outro
  build, foram recusadas. Dezessete restaurações exatas. Duas execuções
  sobre o mesmo snapshot produziram ELF idêntico e IDs distintos.
  Os dois IDs cruzados de expressão e corpo foram recusados.
* A CLI e o programa Harbour concordaram por posição e ID. A guarda
  confirmou duas páginas e rejeitou seis contraprovas. Com o GT
  padrão a primeira tentativa do cliente não forneceu JSON puro.
  O guia usa -gtstd. O exemplo completo passou em instalação separada.
  Não houve sessão de descoberta por operador independente.

## Migração pública

|Antes|Agora|
|---|---|
|N7 indexava 13 PRGs de hbtest e recusava qualquer C original em product.collect|Com init --native-evidence, index e build-product, 13 PRGs e dois outros C na execução, link-proven no sítio|
|N6 e N7 promoviam trace, mapa, tabelas e PP de GCC nos formatos 1 e 2|Versão 3 exige origem hbmk2_elf_v3, provas e cópia independente do recibo. --unit também exige o conjunto completo|
|observe-link e contexto reconstruído em uses, path e call-graph|CLI e leitor de contexto recusam. builds preserva histórico de coleta, sem convertê-lo em nova prova|
|Estado 1, SQLite 200 e IDs antigos|Estado 2, SQLite 201, estado antigo recusado em dois projetos. Sem fallback ou importação|
|Planos traceonly herdados e packages|Continuam exploratórios sem opt-in de eventos. Não alimentam seleção v3|
|Cliente de processo sem verificação própria|Mesmo programa Harbour e guarda adicional que repete a consulta na instalação verificada|

A restrição de cobertura é uma perda funcional. O ganho demonstrado
é a prova no HBP misto e a independência das cinco apresentações no
recorte novo. A guarda não autentica a cadeia de distribuição.

## Custos e regressões

Na coleta clean publicada, init e index levaram 3.992 ms, build
3.040 ms e consulta 1.085 ms. Foram observados 9.383.853 bytes na
medição de armazenamento. Há duas ligações, recompilação de controle
e revalidação de entradas. Uma amostra local não estima o custo
de outro projeto. Ver [medições individuais](presentation.jsonl).

[Resumo da repetição](regression.json) em
0fcfd13d93960c85ec05586cf0c9df3583228767. O lançador terminou com
código 0, incluindo verificação externa de 63 arquivos antes e depois
da coleta. O resultado funcional acumulado permanece **parcial**.

* Na instalação S3, onze desvios rejeitados, S2 fresh com quatro
  cortes, N5 seis verificações em -w1 e -w3 (656, 234, 755), N4
  3/4/2/2, N3 41 alvos e 210 intervalos. savebuff 6/18, alert
  16/94, adir 18/83, readkey 1/15. Nenhuma edição aplicada.
* Na visão histórica da base, N7 teve 12 builds e 29 sítios positivos,
  incluindo three, origem física, expansão, CH e bloco. N6 teve 12
  sítios e 20 cortes com 20 restaurações. Em weak, strong.o para
  atlas e other.o para cable. Em twins, mesmo ELF com archives
  diferentes. Em dynamic, lacuna de prova estática. O sucesso desses
  controles antigos não promove os respectivos recibos a v3.
* Na mesma visão, S1 com onze desvios, S2 com 7 aceitações e 40
  rejeições, N1 com oito em cada perfil, N2B com 21 e N2C com 14.
  N3 reproduziu a distribuição acima. No controle de vida útil,
  240 listas, 218 reutilizações e 288 casos aninhados e adjacentes.
  Escala M19 62, RTL 74, Core 112. Em 74 projetos, 301 descobertos,
  75 excluídos e 226 aceitos. Esses números não medem seleção S3.
* Falhas estritas mantidas em test_operational.py linha 193 (classes),
  runtime_link.py linha 139 (StopIteration ao procurar RESULT) e
  real-gc0 (três ocorrências adicionais em dirscan). Também permanece
  a divergência reservada de menuto. Adoção 11/12, sem responder ao
  registro de GetReadVar na instalação. O fato de compilação em N5
  não preenche esse contrato. Conferidos resultados, diferenças,
  adoção e contagens com [a referência N7](../native-single-build/regression.json).

## Reprodução

Partir do branch publicado, com os pré-requisitos do [guia](../hbci/NATIVE-EVIDENCE.md),
mais Bubblewrap, unshare com namespaces de usuário, rede e montagem,
strace com ptrace permitido, ferramentas históricas da base e espaço
em /tmp. Revisar receitas e hooks antes de repetir. Executar na raiz.

```bash
set -euo pipefail
E=experiments/upstream-intelligence
H=$E/hbci
S=$E/s3-native-evidence
git diff --exit-code "$(cat "$S/PRODUCT")" HEAD -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
bash "$H/regression.sh" all
```

O último comando chama `bash "$S/reproduce.sh" all`. Para repetir
apenas o painel atual usar `bash "$S/reproduce.sh" new`. A campanha
imprime o diretório /tmp/hbci-s3.* e conserva nele prior.log com a
linha /tmp/hbci-n7.* da reprodução histórica. A primeira linha do
prior.log de N7 identifica o laboratório N6. O complemento abaixo
foi executado à parte, usando as mesmas receitas da campanha histórica.
Use o caminho impresso na execução em questão como valor de d.

```bash
n7=$(grep -m1 '^/tmp/hbci-n7\.' "$d/prior.log")
n6=$(head -1 "$n7/prior.log")
unshare -Urn bash "$S/archives.sh" "$d/p" "$n6"
```

Para o uso independente basta o guia. Os blocos de instalação,
consulta, cliente e guarda passaram em prefixo limpo separado.
Os arquivos de resultado versionados são amostras de coletas locais.
Compare decisões e proveniência normalizadas entre repetições.

## Incidentes e continuidade

A restrição local a ptrace impediu a primeira execução histórica.
Repetida com permissão para observar os processos. Na primeira
campanha integrada a montagem de arquivos Git individuais não manteve
o índice histórico consistente. A revisão rejeitou a árvore. Corrigida
a visão privada de metadados com índice da base e objetos em leitura,
sem mudar o checkout ou as expectativas. A repetição completa passou
pelos dois verificadores de árvore. Após a campanha, só documentação,
resultados, complemento isolado e revisão de autoridade.

Risco alto em troca coordenada de ferramentas, recibos e estado ou
alteração transitória restaurada. A referência externa protege a
comparação de integridade e pressupõe origem confiável. Risco médio
de mudança de ABI, depfiles, flags, patch ou ambiente. Detalhes e
dependências indiretas no inventário. A ampliação para pacotes, HBX
e membros de bibliotecas exige fonte de prova própria e nova revisão.
Manter suspensos despacho, inferência, edição, N8 e 91–95.
