# Consultas do Upstream 10

Execute a CLI da raiz do checkout com Python 3.11 ou posterior.

```bash
q=experiments/upstream-intelligence/10-codex-queries/hbq.py
python3 -B "$q" --help
python3 -B "$q" list --unit src/rtl/alert.prg
python3 -B "$q" bind src/rtl/alert.prg --profile original --at 51 4
python3 -B "$q" bind src/rtl/alert.prg --profile original --at 51 25 --json
python3 -B "$q" uses src/rtl/alert.prg --profile original --at 87 10
python3 -B "$q" fun src/rtl/tgetlist.prg HBGETLIST_READMODAL
python3 -B "$q" origin include/hbclass.ch --at 128 74 --unit src/rtl/tgetlist.prg --profile sem-c53
python3 -B "$q" origin include/hbclass.ch --bytes 5563 5564 --json
```

`bind` busca a declaração comprovada de um uso ou identifica a
declaração no ponto. `uses` parte da declaração ou de um uso e segue
os vínculos observados daquele alvo. `fun` procura o nome **registrado**
sem distinção de caixa. `origin` faz a inversa dos fragmentos físicos
do nome registrado. Use `--detail --json` para obter o manifesto, os
IDs nativos, os eventos e as cadeias disponíveis no adaptador.

O primeiro `bind` recupera as linhas abaixo.

```text
  uso W ALERT | cMessage src/rtl/alert.prg:51:4 [1085,1093) → 1
  1. ALERT PARAMETER | cMessage src/rtl/alert.prg:28:17 [765,773)
```

A posição 51:25 produz `R` para o mesmo alvo. A inversa pelo LOCAL
recupera seis usos. O uso de 113:10 aparece na saída abaixo.

```text
     ? | cMessage src/rtl/alert.prg:113:10 [2717,2725)
```

R e W são os papéis publicados para as ocorrências. RW só aparece se
publicado. O sinal `?` indica papel indeterminado. Em detalhe, um
evento de referência do compilador pode acompanhar `?`. A contagem
de intervalos físicos distintos conta cada faixa uma vez. Usos
expandidos contam cada ocorrência no traço. Os eventos de resolução
têm sua própria contagem, inclusive quando uma fusão faz duas
ocorrências compartilharem um evento.

## Coordenadas e escopos

`--at LINHA COLUNA` usa linha e coluna de byte com base 1. LF delimita
linhas. Em CRLF, CR e LF ficam fora da coluna selecionável. Tabs
ocupam um byte. Um caractere UTF-8 pode ocupar vários bytes. Para
colunas exibidas por um editor, converta para bytes na linha original.
O ponto pode cair em qualquer byte de um caractere. `--bytes INÍCIO FIM`
usa base 0 e intervalo semiaberto. Ambas as formas localizam
fragmentos por sobreposição. O formato de saída usa os mesmos
intervalos, sem normalizar quebras de linha ou transcodificar fontes.

Caminhos são relativos à raiz. Um caminho absoluto dentro do checkout
também é aceito. Fixtures admitem o identificador curto publicado. A
CLI confere a correspondência com a fixture disponível. Perfis
históricos com mutações cujos bytes já não estão presentes exigem
`--historical`. Sem `--profile`, o comando apresenta os perfis
selecionados em seções distintas. O mesmo vale para unidades que
abriram um CH. Use `--unit` para restringir a inversa. O número da
alternativa é válido somente na seção onde aparece.

O catálogo é histórico. Os adaptadores usam 08 para registros e
origens de função e 09 para vínculo e acesso de parâmetros e LOCALs.
`registro-funcao-09` informa que há um caso apenas de registro
no conjunto de 09, cujos dados de função podem ser conferidos pela
CLI de 09. Para as origens de função do caso real use 08 via
`fun` ou `origin`. Nenhuma relação cruza uma unidade, um perfil ou
os dois conjuntos de IDs.

## Integridade e validade da resposta

Cada consulta confere o SHA-256 do JSON publicado do adaptador
selecionado e, em seguida, a integridade dos seus casos. O manifesto
do caso lista a unidade e todos os arquivos abertos pelo coletor,
incluindo os CH. Antes de responder em modo de checkout, a CLI lê
esses arquivos e confere tamanho e SHA-256. `sha256_conferido`
significa que esses bytes coincidem com o instantâneo sob as opções
registradas. A revisão do conjunto é um digest do manifesto, e as
opções são as do perfil publicado. A CLI sinaliza que a configuração
atual de compilação não foi comprovada. O manifesto não fixa uma
invocação atual, o ambiente e a resolução futura de caminhos de
include do projeto, nem atesta o conteúdo integral do Core ou do build.
Para isso seria necessária outra coleta com a configuração de interesse.

Divergência de um único arquivo bloqueia a resposta sobre o checkout
naquele caso. Com `--historical`, a CLI pode devolver a evidência do
instantâneo por offsets registrados. A conversão a partir de linha e
coluna só ocorre quando a CLI tem os bytes exatos do arquivo
consultado. A saída indica quando a coluna não está disponível.
No modo padrão, a resposta positiva usa somente dados publicados
para arquivos de entrada com bytes conferidos.

| Status | Código | Leitura |
| --- | ---: | --- |
| `observado` | 0 | Evidência positiva no escopo, eventualmente com papel de acesso indeterminado |
| `insuficiente` | 2 | Faltou evidência ou uma verificação, com motivo no resultado |
| `parcial` | 2 | Há evidência parcial ou escopos com resultados diferentes |

Use `--json` para automatizar a leitura do status global e de
`escopos`. `sem_ocorrencia_observada` e `sem_registro_observado`
sinalizam lacunas da consulta no recorte. Um resultado vazio não
comprova ausência. A CLI somente lê arquivos.

## Reprodução e atualização

```bash
experiments/upstream-intelligence/10-codex-queries/reproduce.sh
```

O reprodutor exige também Git e ripgrep. Ele faz duas rodadas em
áreas inicialmente vazias sob `/tmp/hb-up10.XXXXXXXX`, compara
os resultados determinísticos entre si e com os publicados e
indexa os tempos por consulta. Os tempos variam em cada execução.
`--record` atualiza apenas os três resultados de 10 depois das
verificações. Os testes simulam leituras alteradas em memória.

Para recoletar, use os mecanismos e as precondições de build
descritos nos Upstreams 08 e 09. Para uma unidade adicional, é
preciso definir o PRG, a invocação e os perfis, capturar o manifesto
de dependências e traços nativos e conferir paridade e proveniência
com aqueles verificadores. Em seguida revise os casos, o escopo do
adaptador e fixe de novo os hashes dos JSONs revisados em `DATA`.
O modo padrão desta CLI trabalha com os instantâneos publicados
fixados no código. [Reprodutor de 08](../08-composite-origins/reproduce.sh) · [Reprodutor de 09](../09-local-bindings/reproduce.sh)

[Relatório](REPORT.md) · [Protocolo](EXPERIMENTS.md) · [Resultados](results/) · [Prompts](PILOT.md)
