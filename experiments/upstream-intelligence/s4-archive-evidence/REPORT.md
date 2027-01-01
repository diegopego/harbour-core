# S4 · Quem forneceu OutStd em hbtest?

Em [hbtest.prg 111:4](../../../utils/hbtest/hbtest.prg#L111), o compilador
emitiu a chamada que referencia **HB_FUN_OUTSTD**. Na ligação observada,
a definição veio de **libhbrtl.a(console.o)**, cabeçalho no byte 185822.
O ponteiro do slot 1 aponta a 520064, soma de 519360 da contribuição
e 704 da definição. A marca identifica uma contribuição daquela
instância. Sozinha não identifica o fornecedor de cada símbolo.
A prova termina na definição estática do produto instrumentado.
Origem física, registro na VM, despacho e execução continuam em aberto.

Base 78242395c5f0ec7f0cb2bbe4654cc3c7418ae86b. Produto HBCI 0.18.0
**23e79d562ff8f860ce9bf35bc7ea6121e49aec57**, ABI 16.
[Mandato](SPEC.md) · [Critérios](CRITERIA.md) · [Decisões](DECISIONS.md) ·
[Autoridade](INVENTORY.md) · [Guia](../hbci/ARCHIVE-EVIDENCE.md) ·
[Pergunta](PROMPT.md) · [Dívida](DEBT.md).

|Etapa|Aceite no recorte ensaiado|
|---|---|
|S4.1|Três sítios externos sem prova de membro no S3 instalado. Controle direto positivo. Amostra e reservas congeladas|
|S4.2|Elo demonstrado no link observado, com controle íntegro e outro só com marcas diretas. Sem extrapolar a seleção ao controle|
|S4.3|Consulta instalada, CLI, guarda e cliente Harbour. Prova por posição e ID em dois HBP originais e RTL privada|
|S4.4|Contraprovas de extração, marca, endereço, identidade, deriva e apresentação. Duas correções de leitura de histórico e novos congelamentos|
|S4.5|Campanha cumulativa com resultado funcional parcial. Limites de plataforma, arquitetura, adoção e três falhas históricas|

O [extrato da consulta limpa](proof.json) preserva as identidades do
build 9453e6b7a678620906b37b87cb47c04922f990af0744b136bc15fe01b2efd60a,
com caminhos abreviados. A relocação a 48 bytes do início da tabela
resulta no endereço de slot 1900624. O addend relativo 520064 chega
à função global de 216 bytes. O painel de contagem é outro build
com seus próprios IDs. Nenhuma junção entre os dois.

## Projetos originais

Universo de [105 descritores](../s3-native-evidence/census.tsv)
reconferido, amostra dirigida de 10, outros 95 fora da amostra.
D é descoberta do perfil e E é elegibilidade. T e I são tentativas e
gerações aceitas. Excluídos correspondem a D menos E. Nenhum descritor
ou fonte alterado. Os controles normais de S3 são experimentos
separados. Uma recusa de segurança não prevê o resultado da ferramenta.

|Projeto|D/E/T/I|Controle e primeira lacuna|
|---|---|---|
|utils/hbtest/hbtest.hbp|13/13/13/13|PIE com 15 objetos, incluindo rt_miscc.c e auxiliar. Ver abaixo|
|tests/hbpp/hbpptest.hbp|2/1/1/1|Reserva, PIE. __PP_INIT em 18:9 aponta a libhbpp.a(pplib.o), offset 742056. Sem origem física|
|tests/multifnc/multifnc.hbp|3/0/0/0|S3, linha 2 recusada. O controle normal com opção de conflito liga|
|extras/httpsrv/uhttpd.hbp|9/0/0/0|S3, linha 3 recusada. Controle normal falha no ambiente com status 7|
|contrib/hbformat/hbformat.hbp|3/0/0/0|S3, HBX na tarefa. Controle normal produz biblioteca sem provar uso em executável|
|utils/hbi18n/hbi18n.hbp|1/0/0/0|Segurança, condição da linha 6|
|tests/extend1.hbp|268/0/0/0|Segurança, -warn na linha 1. Vizinhos descobertos não são a receita|
|contrib/hbformat/utils/hbformat.hbp|1/0/0/0|Segurança, linha 11, antes de observar pacote|
|contrib/hbnetio/utils/hbnetio/hbnetio.hbp|3/0/0/0|Reserva, fora da admissão|
|utils/hbmk2/hbmk2.hbp|1/0/0/0|Reserva adicional, fora da admissão|

A barreira de HBC ficou intacta. Havia outro executável elegível.
O perfil nativo não interpreta as condições dos descritores para
inferir quais arquivos participaram.

### Denominadores de construção

|HBP|Slots|Diretos|Archive|Sem prova|Definições de archive distintas|Membros fornecedores distintos|
|---|---:|---:|---:|---:|---:|---:|
|hbtest|421|38|271|112|174|79|
|hbpptest|14|0|10|4|10|7|

Em hbtest, o conjunto de 38 slots externos já selecionados em S3
foi preservado **38/38**, verificado por unidade, identidade de slot,
símbolo e endereço. Nenhum deles foi reclassificado como membro.
Os 271 adicionais se distribuem em 211 de hbrtl, 46 de hbvm e 14 de
hbrdd. Nenhum de hbpp. Em hbpptest, 7 de hbrtl, 2 de hbpp e 1 de
hbvm. Os 112 e 4 restantes não têm a dupla com destino final admitido.
Contagem de slot inclui referências que não demonstram uma invocação.
Uma mesma definição pode atender várias unidades e várias ocorrências.
A consulta singular exige também a seleção emitida da expressão.

|Sítio de hbtest.prg|S3 antes da extensão|Evidência no painel S4|
|---|---|---|
|111:4 OUTSTD|static-link-proof|console.o, 519360 + 704|
|112:59 HB_EOL|static-link-proof|console.o, 519360 + 384. Emissão constatada após PP|
|126:14 LOWER|static-link-proof|strcase.o, 713824 + 0|
|147:4 MAIN_HVM|link-proven|rt_hvm.o e rt_hvm.prg 52:11. Sem prova de despacho|

O controle rt_date.prg 58:11 deu zero ocorrências nessa posição
dentro de HBTEST. Não converti a presença do slot de YEAR em prova
de chamada naquela coordenada. As reservas rt_file.prg 66:12 e rt_misc.prg 101:14 deram FCREATE em philes.o e ERRORNEW em errapi.o por posição e ID.

## Receitas privadas

|Amostra|Resultado e primeira lacuna|
|---|---|
|RTL6, driver mínimo, alert e adir|3/3 aceitos. 31 slots, 22 de archive, 18 definições em 15 membros. Nove sem prova com apenas hbrtl observada. Quatro têm final sem candidato marcado e cinco sem final admitido|
|alert.prg 57:21|HB_FUN_HB_COLORINDEX, byte 176, libhbrtl.a(colorind.o), cabeçalho 183850|
|adir.prg 70:4|HB_FUN_HB_FNAMESPLIT, byte 80, libhbrtl.a(fnsplit.o), cabeçalho 397850|
|RTL7 com start, browse, browdb, tbrowse|4/4. Duas ligações diretas preservadas até browdb.prg 47 e tbrowse.prg 301|

Os dois sítios RTL6 eram unknown em S3, inclusive na repetição de
archives.sh. A recuperação é de membro no novo build privado. O
resultado histórico N6 não é promovido, nem a fonte do membro provada.

## Sintéticos e falsificação

|Escopo|Observação|
|---|---|
|ELF isolado, gêmeos de bytes idênticos em dois arquivos|Dois disponíveis, um extraído. A inversão da ordem trocou o selecionado entre left e right. Sem a marca específica perde-se a seleção em ambas as ordens|
|ELF isolado, forte e fraco|Dois membros extraídos. O segundo atende need, a referência a pick seleciona o primeiro. Só fraco, sem prova|
|ELF isolado, dinâmico e alias|Importação indefinida no PIE e candidato sem marca no primeiro. Alias extraído no segundo. Zero seleções em ambos|
|Complemento ELF|Dois same.o no mesmo arquivo, nomes STT_FILE iguais, offsets 88 e 1372. Thin e truncado recusados. Com seções por função e GC, duas presentes, uma retirada, zero marcas|
|CLI, mixed, macro e three|Três aceitos e bloco preservado, três restaurações em mixed. Macro sem origem, restaurada. Three com três aceitos e dois elos provados|
|CLI, pair, weak, dynamic e twins com HBC|Quatro recusas antes de obter receita. Sem recuperação por essas vias|

O painel ELF isolado usa ligação efetiva de C e testa o último elo.
Não conta como ocorrência Harbour. O controle externo de [panel.py](panel.py)
lê o fluxo binário de ar p e offsets ELF diretamente por struct, sem
importar o projetor instalado. Verifica conteúdo e instância, etiqueta,
seção, endereço e tamanho em todas as definições distintas das três
construções. Não é uma segunda implementação do linker. Os ensaios
usam ferramentas e instalação confiáveis. Não foi executado aplicativo
real nem realizada sessão independente de descoberta por operador.

## Intervenção e custo observado

O [controle independente](intervention.jsonl) comparou os quatro
arquivos de hbtest byte a byte fora dos registros locais alterados.
De 341 membros, 337 tiveram marca, incluindo 277/280 da RTL.
A presença de uma função no arquivo não depende de haver um sítio
que a consulte. As cópias somaram 7.288.714 bytes. A pasta do build
limpo ocupou 19.355.000 bytes na soma dos arquivos, sem incluir o
índice. O executável normal tinha 2.130.536 bytes, o controle direto
2.132.920 e o observado 2.137.768. Entre as seções comparadas mudaram
.symtab, .strtab e .note.gnu.build-id. Esta última é a exceção alocada
de S3. Os efeitos sobre ferramentas que usam STT_FILE ou tamanhos
de símbolos locais impedem tratar a cópia como artefato de distribuição.

Em uma [amostra com concorrência](presentation.jsonl), init e index
levaram 8.166 ms, a construção 7.244 ms e a consulta 2.196 ms.
O [controle de atualização](update.json) usou a receita RTL6 com uma
mudança em cópia privada de alert.prg. A página passou a stale, update
reutilizou duas gerações de três e a nova construção recusou o ID
anterior. A primeira consulta levou 182 ms e as três repetições
211, 210 e 191 ms, 17.909 bytes cada. Máximo ru_maxrss dos filhos
46.392 KiB. São amostras locais, sem estimativa para outros ambientes.

## Contraprovas de integridade

* [Cortes](cuts.jsonl) com mensagens e mapa plausíveis. Sem evento,
  montagem, dependências de controle ou paridade de alocação, quatro
  construções recusadas. Sem ponteiro e com marca deslocada, extração
  observada e decisão unknown. Sem marca, extração indeterminada.
  Main_HVM preservado nos três casos locais e controle final restaurado.
* [Painel](panel.jsonl). Dez consultas stale e seis restaurações nos
  testes de cópia, pedido de montagem, depfile, PIE e substituição do
  original no mesmo caminho em namespace privado. Dois cruzamentos de
  ID recusados, inclusive entre produtos v4 com ELF idêntico. Leituras
  históricas de três builds no mesmo snapshot, dois formatos, recusa
  de uses para os três. ID inexistente e paginação esgotada sem linhas.
* Seis sítios principais, cada qual consultado por posição e ID pela
  CLI e programa Harbour. Guarda positiva para cada página e rejeição
  da versão trocada. O [guia instalado](../hbci/ARCHIVE-EVIDENCE.md)
  foi repetido em outro prefixo com apenas a RTL marcada. O resultado
  de 249 seleções inclui 38 diretas e 211 da RTL.
* Controle limpo mais perturbações em hbmk2, harbour, ld, objcopy,
  gcc e bwrap com a mesma assinatura de projeção. O primeiro wrapper
  de ruído tentava escrever fora da parte gravável da montagem de ld.
  O laboratório passou a descartar mensagens e contar ativações onde
  há permissão. A contagem não mede todos os processos da montagem.

## Incidentes e revisões

A primeira reprodução N7 esbarrou na restrição local de ptrace.
Repetição autorizada com isolamento e strace. O produto inicial
55072381ddce6dca914e345c61fa28f5bc1c7279 passou na consulta da reserva
mas builds rejeitava v4. Em d8ce5897c841c8bf100dc040c913c7ce28d5c175
a listagem admitiu v4. O exercício do guia expôs um filtro descartado
já na base. A página trazia plano e recibo com um único ID solicitado.
O controle singular falhou e a alteração em 23e79d562f preservou o
argumento para o filtro existente. Não houve ajuste da seleção aos
resultados das reservas. Cada nova reserva foi fixada antes da correção.

O painel intermediário também encontrou uma resposta sem resolution
em measure.py, durante mudanças de HEAD. A referência do checkout
integra a atualidade do perfil. Não isolei causalidade. A mesma
instalação intermediária repetiu current.sh em área nova com a árvore
estável e passou. A campanha final foi executada com árvore estável
em af86e8c01c990d396e07327b4dc541cafa4f9b4d.

## Regressões

O lançador terminou com código 0. A [comparação](regression.json) cobre os dados estruturados. A reprodução
histórica usa a árvore da base para os arquivos divergentes, HEAD e
índice privados e objetos Git somente em leitura. Mantém as expectativas
de cada época sem usar suas autoridades retiradas para selecionar v4.

* Atual. Guarda de 56 arquivos de runtime e 17 grupos. Onze desvios
  rejeitados. Prefixo de 64 arquivos verificado antes e depois, S2
  fresh e controles N5 em -w1 e -w3, N4 com 3/4/2/2. N3 preservou
  savebuff 6/18, alert 16/94, adir 18/83 e readkey 1/15, total
  41 alvos e 210 intervalos sem aplicar edições ao Core.
* S3. Originais, transição, cliente, corpo com 457 linhas, oito
  alterações físicas e nove no SQLite com restauração, IDs cruzados,
  cortes, RTL privada e sintéticos. Perturbações S3 preservadas.
  [Complemento RTL e HBC](s3-archives.jsonl).
* N7 com 12 construções e 29 sítios. N6 com 12 sítios, 20 cortes e
  20 restaurações. S1 e S2, incluindo 7 aceitações e 40 rejeições da
  guarda. N1 com oito em cada perfil. N2B com 21 e N2C com 14.
  Preservadas 18 receitas. Escala M19 62, RTL 74 e Core 112. Censo histórico de 74 projetos,
  301 descobertos, 226 aceitos e 75 excluídos. Esses denominadores
  pertencem às cargas históricas.
* Adoção histórica 11/12, ainda sem responder ao registro de GetReadVar.
  Persistem as três falhas estritas em test_operational.py 193, classes,
  runtime_link.py 139, RESULT, e real-gc0, três ocorrências adicionais
  de AFILE. Permanece a diferença de menuto. O controle de adoção não
  é uma sessão independente de uso do produto S4. Nenhuma nova falha
  reproduzida na campanha final.

## Reprodução

Usar o checkout revisado, Bash e os requisitos do
[guia](../hbci/ARCHIVE-EVIDENCE.md), mais GNU ar, strace com ptrace
permitido, ferramentas históricas de S3, namespaces de rede, montagem
e usuário e espaço em /tmp. Revisar receitas e ferramentas antes.
A árvore e a referência de instalação precisam ficar estáveis.
Executar na raiz, sem aplicações reais.

```bash
set -euo pipefail
umask 077
E=experiments/upstream-intelligence
H=$E/hbci
S=$E/s4-archive-evidence
git diff --exit-code "$(cat "$S/PRODUCT")" HEAD -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
bash "$H/regression.sh" all
```

O último comando chama bash "$S/reproduce.sh" all. Para o painel atual
isolado usar bash "$S/reproduce.sh" new. Os complementos abaixo foram
executados separadamente e não alimentam a consulta instalada. Usar
como d a pasta /tmp/hbci-s4.* desta execução. Os caminhos dos ensaios
históricos são anunciados em prior.log de cada laboratório pai na
sequência d, s3, n7 e n6. Atribuir s3, n7 e n6 aos respectivos
diretórios privados desta campanha.

```bash
python3 -B "$S/intervention.py" "$d"
unshare -Urn python3 -B "$S/extra.py" "$d/p"
unshare -Urn python3 -B "$S/update.py" "$d/p"
unshare -Urn bash "$E/s3-native-evidence/archives.sh" "$s3/p" "$n6"
python3 -B "$S/compare.py" "$d" "$n7" "$n6"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
```

## Continuidade

A capacidade recuperada é utilizável no recorte GNU estudado. Os
principais riscos transferidos são estabilidade do ambiente, evolução
do ELF e do linker, custo das cópias e confusão entre presença e
seleção. Manter a opção explícita, os controles de perda e a guarda
externa. A [dívida](DEBT.md) inclui formatos, proveniência física e
adoção. Sem autorização para avançar a N8, 91–95, inferência, fluxo,
despacho certificado ou edição automática.
