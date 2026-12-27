# HBCI · Ciclo 7 · Grafo de chamadas

O candidato HBCI 0.7.0 consulta relações de chamada por declaração
compilada, perfil e snapshot. Diego e Codex podem localizar chamadores
e chamados de uma rotina estática, explicar cada ocorrência e estimar
impacto ao mover uma rotina. Uma fronteira externa sem link observado
expõe candidatos. A evidência de execução pertence à sessão que a produziu.

Base `7ad94f5b3e714a101d98bb40629ede2c715e5fab`, branch
`experiment/hbci-51-55-calls`. Configuração declarada por Diego
GPT-6.2 Sol, Light e Standard. A execução ocorreu sem subagentes.
Nenhum custo de modelo foi medido.

## Aceite

| Etapa | Estado | Evidência e limite |
|---|---|---|
| 51 | Completo no recorte | Dois LocalLeaf STATIC em unidades distintas têm IDs diferentes. Walk tem duas ocorrências físicas na mesma linha e uma ocorrência PP, cada uma com ID próprio. A raiz por nome homônimo exige desambiguação |
| 52 | Completo no recorte | Choose em perfis separados tem 0, 1 e 2 candidatos Harbour. O link sem provedor falha, o link Harbour seleciona first.prg e a ordem dos dois archives C alterna first.c e second.c. A seleção continua vinculada ao contexto explícito do build |
| 53 | Parcial | A tomada de referência, a criação lexical de bloco e a passagem explícita dos dois tipos de argumento têm registros distintos. A fixture isolada observou Called e BlockBody e retornou 30. O grafo expõe Exec como despacho em aberto. A junção entre a sessão observada e o índice permanece pendente |
| 54 | Completo no recorte | Ciclos próprios e mútuos terminam. O caso diamante preserva as duas arestas para Common. A busca registra um caminho mínimo por visita, com IDs de aresta. Paginação, truncamento, geração ausente, histórico e outra configuração foram exercitados |
| 55 | Completo no recorte | A movimentação de Common cria duas novas gerações e reaproveita other.prg. O outro perfil continua atual. Core fornece Alert e a ocorrência candidata de errsys.prg. O cliente Harbour reproduz os IDs das páginas da CLI e exercita erros, JSON e argumentos literais |

## Identidades e decisões

- A declaração tem ID `namespace:geração:escopo`, unidade, receita,
  visibilidade e posição quando disponível. O símbolo compilado tem
  ID próprio e slot observado. O perfil e o snapshot ficam na resposta,
  pois uma geração pode ser reaproveitada por snapshots e perfis.
- A ocorrência física mantém intervalo de bytes e ID. Uma ocorrência
  indireta mantém ID próprio, nó de origem PP e hierarquia conforme o
  observador. A emissão tem ID, proprietário e offset. A associação é
  delimitada pela geração, símbolo, proprietário e papel compilados.
  Um destino pode ter várias ocorrências no mesmo relacionamento.
- A associação interna vem do compilador oficial instrumentado em área
  privada. Nomes públicos indexados geram candidatos. Apenas o produto
  e mapa de link observados promovem uma seleção de build. Um destino
  nativo pode carregar evidência de objeto e provedor sem ID de
  declaração Harbour. Uma chamada expandida para entrada C local conserva esse estado,
  inclusive com uma função Harbour pública homônima em outra unidade.
  O replay de link no grafo cobre ocorrências
  físicas resolvidas pelo caminho de link já existente.
- A passagem guarda ordinal, tipo da expressão e origem quando
  disponível. A lista de argumentos vem da expressão oficial na emissão.
  A criação de bloco corresponde ao escopo reconhecido pelo compilador.
  A observação em runtime usa marcadores de corpo da fixture, sessão e
  hash do executável. Os marcadores confirmam aquele ensaio. A
  classificação de mensagens dinâmicas conserva o seletor compilado.
- A indexação usa compilador e PP oficiais sem executar os PRGs.
  A fixture de callback roda separadamente, com produto e bibliotecas
  montados para leitura, namespace de rede e PID, ambiente mínimo e
  limites de recurso. As regras de analisabilidade opcional, declarações
  explícitas, contratos e fronteiras de confiança permanecem aplicáveis.
  A associação entre argumentos, parâmetros e consumidores fica para
  o trabalho autorizado de fluxo de valores.

## Travessia, snapshots e limites

`call-graph` escolhe uma raiz por nome inequívoco ou ID de declaração.
`callers` e `impact` invertem a adjacência. A busca em largura visita
cada declaração no máximo uma vez e retém a primeira cadeia mínima.
Arestas de retorno e de convergência continuam visíveis, inclusive
aquelas que chegam a uma declaração já visitada. Uma dependência de
bloco expressa alcance lexical. Candidatos, referências sem invocação,
despacho dinâmico e destinos externos sem prova aparecem como folhas.
As folhas candidatas delimitam o alcance que se pode sustentar.

`path` na relação lista IDs das arestas desde a raiz. Guarde o snapshot,
a direção, o build e os limites para reconstruir a cadeia em páginas
sucessivas. `--details` inclui as ocorrências. O percurso admite
profundidade 1 a 64 e orçamento de 1 a 100.000 arestas examinadas.
`truncated` informa profundidade ou orçamento. `next_offset`
descreve somente a paginação da parte percorrida, em páginas de 1 a 100
relações. A reconstrução do grafo lê a visão selecionada a cada
processo. Os limites da busca atuam depois dessa leitura.

A edição recusa consultas correntes obsoletas. Depois de atualizar,
um ID ausente da nova geração tem diagnóstico próprio. Um ID de outro
perfil também é diagnosticado. Um snapshot histórico explícito
preserva seu recorte enquanto retido. O deslocamento da página acompanhado do
snapshot corrente verifica a continuidade da leitura.

## Uso prático

- **Quem chama a folha STATIC que pretendo alterar?** Selecione o ID da
  unidade e consulte os chamadores. As duas folhas homônimas se mantêm
  distintas. Em Walk, examine cada chamada física e a expansão do CH.
- **Qual unidade fornece Choose nesta configuração?** Consulte os
  candidatos da visão e o contexto de link observado. O replay troca
  o archive escolhido quando a ordem muda. A conclusão vale para
  aquele build.
- **Que manutenção acompanha mover Common?** Compare as duas versões.
  Na primeira, os chamadores locais têm associação confirmada. Na
  segunda, os chamadores externos precisam de prova de seleção.
  Em Core, errsys.prg contém uso candidato de Alert. O impacto
  transitivo através dessas fronteiras depende de evidência adicional.
- **O callback chegou a executar?** A consulta diferencia tomar e
  passar referência e criar e passar bloco. O ensaio isolado oferece
  observações dos corpos executados na fixture. Para código geral,
  a associação com o alvo dinâmico exige prova adicional.

## Medições

| Consulta | Amostras | Processo p50 | Construção p50 | Travessia p50 | RSS máximo | Bytes por resposta |
|---|---:|---:|---:|---:|---:|---:|
| Walk, PRG/CH, 2 unidades | 12 | 70,671 ms | 0,907 ms | 0,0130 ms | 27.664 KiB | 8.408–8.408 |
| Chamados de Alert, Make Core, 112 unidades | 8 | 740,873 ms | 630,352 ms | 0,0175 ms | 81.544 KiB | 5.906–5.907 |
| Impacto em Alert, Make Core, 112 unidades | 8 | 711,666 ms | 603,379 ms | 0,0110 ms | 81.456 KiB | 2.374–2.375 |

A coluna processo inclui inicialização, verificação de atualidade, leitura,
construção, percurso e serialização. São processos novos, com cache do
sistema operacional disponível. A regressão cumulativa também usava
a máquina durante parte das medições. Os JSONs conservam todas as
amostras e a granularidade do temporizador.

A primeira indexação da aplicação levou 120,773 ms e o update sem
mudança, 74,328 ms. Mover Common levou 99,331 ms, com 2 unidades
coletadas e 1 reaproveitada. O estado das suítes de aplicação acumulou
8.309.960 bytes, incluindo históricos e contextos de link. Em Make
Core, a primeira coleta de 112 unidades levou 14.191,104 ms e o
reaproveitamento das 112 levou 181,913 ms, com 62.952.580 bytes
de estado. Medições da aplicação e do Core descrevem cargas distintas.

[Amostras da aplicação e cliente](results/calls.json) ·
[Amostras do Core](results/core.json) · [Sessão de callback](results/runtime.json)

## Regressão cumulativa

| Recorte | Resultado do candidato |
|---|---|
| Receitas e produtos | 18/18, com os gabaritos de produto e as projeções históricas do compilador |
| RTL Make | 74/74 unidades coletadas, 38 fora do perfil dentre as 112 descobertas |
| Core Make | 112/112 aceitas, 38 coletadas e 74 aproveitadas do perfil RTL nessa bateria |
| Direto m19 | 62/62 coletadas |
| Contrib | 74 descritores, com 15 aceitos, 58 recusados e 1 excluído. Os motivos por descritor estão na evidência. O lote histórico de 301 é outro recorte |
| PP e semântica | Cinco etapas PP, quatro controles de revisão PP e seis grupos semânticos com checagens de integridade |
| Link, VM e HRB | gc0 a gc3, seleção nativa, três envios, três rotas HRB, duas sessões e cinco fluxos mutados recusados |
| Compatibilidade e recuperação | ABI inválido e Make divergente recusados, reversão nos prefixos de teste, corrupção controlada recuperada |
| Distribuição e adoção | Compilador, manifesto e instalação privados, controle de pacote alterado, 12 consultas comparadas aos gabaritos e retorno ao pacote anterior |

O ensaio do grafo sobre Alert e errsys.prg também criou um perfil RTL
filtrado com 2 unidades dentre as 74 elegíveis. O benchmark Make Core
tem primeira coleta própria das 112 unidades. Os testes herdados da base
0.6.0 e do candidato 0.7.0 usam o mesmo conjunto de receitas e a evidência
inclui as amostras de compilação das duas execuções. O SQLite da bateria
cumulativa mede 87.597.056 bytes na referência registrada do Ciclo 6
e 90.525.696 bytes no candidato.

Na carga de armazenamento com 34 updates quentes por versão, a base
reexecutada do Ciclo 6 teve p50 de 74,41 ms e p95 de 85,59 ms.
O candidato teve p50 de 79,42 ms e p95 de 87,16 ms.
A carga antes da retenção ocupou 2.961.408 e 3.362.816 bytes,
respectivamente. Depois da retenção, 974.848 e 1.089.536 bytes.
A projeção das 188 ocorrências foi validada contra a referência de
armazenamento. O pico de RSS nessa carga foi de 27.816 KiB na base
e 27.712 KiB no candidato.

[Regressão, tempos por receita e recusas por perfil](results/regression.json)

## Reprodução

```bash
lab=experiments/upstream-intelligence/51-55-calls
"$lab/reproduce.sh" calls
"$lab/reproduce.sh" runtime
"$lab/reproduce.sh" core
"$lab/reproduce.sh" historical
```

O modo histórico valida a especificação do Ciclo 6 no SHA aprovado,
todos os demais SPECs históricos e os controles de adulteração. Os modos
usam prefixos privados e descartam seus produtos. Runtime precisa de
`unshare` e `bwrap`. A compilação do cliente usa `hbmk2`, JSON e
processos de Harbour Core. O candidato preserva a leitura de ABI 4 a 8,
o formato SQLite e `hbci.path` versão 1. Snapshots anteriores
conservam a cobertura do ABI que os produziu. O grafo apresenta um contrato
experimental `hbci.call-graph` versão 1.

A descoberta independente da etapa 50 continua pendente. Os testes
deste ciclo são roteirizados. A entrada e o gabarito de uma sessão futura
estão em arquivos separados. [Pacote de avaliação](DISCOVERY.md)

[Prompt Codex](../hbci/AGENTS-HBCI.md) · [CLI](../hbci/ADOPTION.md) ·
[Cliente Harbour e compilação](HARBOUR.md) · [Decisões](DECISIONS.md) ·
[Tentativas](PROGRESS.md) · [Dívida](DEBT.md)
