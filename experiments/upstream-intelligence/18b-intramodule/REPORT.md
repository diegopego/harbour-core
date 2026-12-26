# Relatório do Marco 18B

O índice vivo agora liga variáveis, escopos, capturas, chamadas e
referências a funções na mesma geração SQLite. O compilador oficial
seleciona as entidades. O Codex pode navegar por posições ou nomes do
catálogo, abrir a inversa, verificar a revisão e repetir a receita
depois de uma edição.

## Arquitetura e decisões

O build consolida a instrumentação num patch aplicado aos arquivos
indispensáveis da revisão oficial
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Os eventos passam por um
TSV v3, pelo validador e por uma transação SQLite. O PP fornece
origens físicas e transformações. O compilador fornece identidades
de descritores e associações de símbolos. P-code, resultado da
compilação e fatos semânticos são etapas distintas. O runtime e o
observador consolidados dispensam a execução sequencial dos
experimentos de origem. [Arquitetura](ARCHITECTURE.md) · [Contrato](CONTRACT.md)

| Área | Demonstrado |
| --- | --- |
| Declarações | PARAMETER, LOCAL, STATIC de módulo e função, parâmetros de bloco, FUNCTION e PROCEDURE, homônimos e proprietários distintos |
| Acessos | R, W, RW, A, inicialização explícita e por dimensão, posições separadas em atribuição reescrita e deduplicação por intervalo |
| Acesso U com vínculo | HB_PIsByRef seleciona o parâmetro e substitui o argumento pelo slot. A ocorrência conserva a declaração, sem classificação indevida como leitura, escrita ou endereço emitido. |
| Blocos | Blocos curtos e estendidos, parâmetros, aninhamento e captura de locals. Quando o bloco interno usa LOCAL da função, o descritor pode pertencer ao bloco externo. |
| Rotinas | Chamada direta, DO, referência @Nome(), rotinas STATIC, direções recebida e originada e seleção sem alvo intramódulo confirmado |
| PP | Argumento, literal de CH, substituição, concatenação e gatilho com diagnóstico. A prova preserva o alvo nativo em proveniência se a ocorrência expandida não admite intervalo único. |
| Atualização | Edição de PRG e CH, sombreamento, perfis, histórico explícito, reimportação idempotente, interrupção e rejeição de tickets antigos |

Na integração, a redução de `x := x + y` deixou de perder a
posição de leitura, inclusive quando o destino é a própria
inicialização. A instrumentação de captura observa a inserção
do objeto destacado antes de distinguir o descritor que o
resolvedor devolve em seleções posteriores. Os eventos do quadro
confirmam o pai lexical. Um bloco estendido cuja abertura ocorre
antes de existir o quadro externo recebe diagnóstico e se abstém.

## Gabaritos e regressão

Os gabaritos foram determinados a partir dos fontes e executados
em duas áreas independentes. Os denominadores contam posições
selecionadas por receita e revisão em cada rodada.

| Recorte | Positivos comprovados por rodada | Falso vínculo, ausência prevista, duplicação |
| --- | --- | --- |
| Núcleo do 18 | 19/19 declarações, 43/43 usos, 3/3 inicializações | 0, 0, 0 |
| Variáveis novas em unit.prg | 16/16 declarações, 38/38 usos, 8/8 inicializações | 0, 0, 0 |
| Chamadas e referências de unit.prg | 14/14 destinos intramódulo, com 2 posições externas sem destino comprovado | 0, 0, 0 |
| Capturas de unit.prg | 4/4 descritores com slot na tabela emitida, dois por perfil | 0, 0, 0 |
| Casos reais adicionais | 4/4 destinos de chamada e 1/1 vínculo de captura em dirscan e menuto | 0, 0, 0 |
| Introspecção e inicializador | 1/1 vínculo com acesso U. 2/2 leituras e 1/1 inicialização na LOCAL atribuída pela redução. | 0, 0, 0 |

Os testes também verificaram seis abstenções de posição sobre
gatilhos de PP em unit.prg, duas no quadro inconclusivo, uma no
comentário de menuto e duas na expansão TOUCH do gabarito do 18.
A tentativa de capturar o parâmetro de um bloco externo foi
rejeitada com E0005. A amostra real usa dirscan, wait e menuto,
com chamadas recursivas, LOCALs, parâmetros, captura e uma função
STATIC de resolução posterior. O caso reservado novo foi
menuto. O primeiro ensaio confirmou o destino e a abstenção no
comentário. Wait preserva o caso reservado do 18.

O compilador de referência, o instrumentado desligado e o
instrumentado ligado coincidiram em **18 receitas por rodada** no
status, stdout, stderr e produtos públicos C/PPO/PPT, inclusive para
as receitas inválidas. As tabelas Bison e os 113 códigos de token
coincidiram. O comparador usa bytes iguais dentro da receita e
da área. Os hashes públicos podem variar entre áreas porque a
invocação registra caminhos temporários. A projeção lógica foi
idêntica e teve o hash versionado em
[projection.sha256](results/projection.sha256).

Passaram os controles de PRG e CH editados, include prioritário novo,
perfis ambíguos, coleta misturada, truncamento, manifesto divergente,
origem incompatível, descritores e símbolos pendentes, falha de
escrita em /dev/full, versão legada, compilação inválida e morte de
processo antes do commit. Nenhum controle inválido promoveu geração.
A reimportação idempotente e a coleta atrasada com a mesma revisão
foram verificadas. A duplicação injetada de um evento produziu
uma ocorrência física com dois eventos. SQLite retornou
`integrity_check=ok` e `foreign_key_check` vazio. O inventário do
checkout, ignorados e índice Git coincidiu dentro da execução.

[Gabaritos](GABARITOS.md) · [Medições e paridade](results/evidence.json)

## Medições

As faixas são mínimo e máximo de duas rodadas. Coleta é o tempo
do subprocesso Harbour. Ingestão inclui validação e a transação.
Consulta inclui inicialização do Python, SQLite, revalidação e
serialização. Os bytes vêm da resposta serializada original.

| Caso | Coleta (ms) | Ingestão (ms) | Consulta (ms) | Resposta (bytes) |
| --- | ---: | ---: | ---: | ---: |
| CPATH em dirscan | 1,96–2,81 | 11,16–15,89 | 40,26–52,99 | 3.127 |
| CKEY em wait | 2,18–3,03 | 10,74–15,04 | 37,93–52,78 | 2.419 |
| Captura na fixture gc0 | 1,29–1,63 | 7,87–13,11 | 41,63–49,62 | 4.510 |
| Captura na fixture gc3 | 1,26–1,92 | 7,60–13,48 | 57,71–60,59 | 4.510 |
| Inversa de chamadas HELPER gc0 | 1,29–1,63 | 7,87–13,11 | 43,46–54,45 | 5.710 |
| LOCAL depois de edição | 1,12–1,39 | 8,72–9,67 | 40,59–50,65 | 2.124 |

A soma de coleta e ingestão na atualização foi de 6,98–10,45 ms para edição de PRG, 6,03–10,12 ms para sombreamento e 6,15–10,74 ms para recuperação após edição de CH. Esses números excluem o tempo de inicialização da CLI.

O build completo levou 11,36–14,30 s. Ao fim da bateria, o SQLite ocupou 622.592 bytes e os fluxos somaram 406.682–406.704 bytes por área. Há fluxos válidos, recusados e duplicados nesse total.

## Consultas reais e uso pelo Codex

- Em `dirscan.prg:90:30`, a posição de leitura aponta a
  `HB_DIRREMOVEALL.CPATH` em `83:17`, com oito usos observados.
- Em `dirscan.prg:76:11`, a chamada seleciona `HB_DOSCAN` em
  `51:17`. Em `66:22`, o bloco de `65:16` captura a LOCAL
  `ARESULT` de `55:10`.
- Em `wait.prg:77:11`, `__WAIT.CKEY` resolve para `52:10`,
  com cinco usos observados.
- Em `menuto.prg:212:32`, `__MENUTO` chama `HITTEST` em
  `301:17`. `menuto.prg:217:36` está em comentário e não retorna
  vínculo.

A CLI serve para verificar um uso observado em contexto antes de
editar, delimitar usos já encontrados e revalidar a unidade após a
edição. O agente precisa conservar o perfil e o estado. Uma lista
vazia significa zero usos observados. A cobertura é parcial.

[Comandos copiáveis](README.md) · [Exemplos JSON](results/examples.jsonl)

## Limitações e próximos passos técnicos

- A localização é completa apenas em ocorrências observadas com
  origem única. Tokens normalizados sem mapeamento, ramos inativos,
  expansões sem intervalo único e reduções que descartam ou
  recriam expressões podem ficar fora da projeção por posição.
- Quadro e proprietário são demonstrados nos pontos instrumentados,
  inclusive aberturas de bloco. A ferramenta não atribui um escopo
  a cada byte de whitespace ou comentário. Construções de blocos
  com quadro inconclusivo mantêm abstenção. O inicializador de
  LOCAL estendida emitido diretamente na pilha tem cobertura parcial.
- Seleção nativa no compilador sustenta as relações de rotina.
  Chamadas reduzidas a opcodes especializados podem não produzir
  seleção no caminho observado. Bibliotecas, linker, memória
  dinâmica, despacho, macros e VM não foram demonstrados.
- A receita usa a invocação direta e Linux. Consultas verificam
  arquivos individualmente e existe uma janela entre revalidação
  e resposta. Os resultados não medem cobertura global do Core.
- Para evoluir este desenho, ampliar a observação de reduções
  nativas que ainda removem a origem, capturar a receita efetiva
  do build e medir retenção de gerações e custo dos índices antes
  de escalar a quantidade de unidades.

## Reprodução e histórico

Execute `experiments/upstream-intelligence/18b-intramodule/reproduce.sh`
na raiz. O modo `--evidence` imprime o resultado completo com
medições e hashes. Ambas as áreas temporárias são limpas na saída.

O operador declarou GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes. O Upstream 18 publicado foi
usado na base `ad5a6b1f73f665f22fbc84b610e511ea2aacfe98`. O commit
da especificação é `96ef442712`. O commit da implementação validada
é `63dae6e4241f8289a8bc16e2706df5fd6b77949d`. O commit seguinte registra este relatório.
A referência de publicação é `experiment/upstream-18b-intramodule`
no fork `diegopego/harbour-core`.

[Implementação validada](https://github.com/diegopego/harbour-core/commit/63dae6e4241f8289a8bc16e2706df5fd6b77949d)
· [Testes](https://github.com/diegopego/harbour-core/blob/63dae6e4241f8289a8bc16e2706df5fd6b77949d/experiments/upstream-intelligence/18b-intramodule/test_intramodule.py)
· [Reprodutor](https://github.com/diegopego/harbour-core/blob/63dae6e4241f8289a8bc16e2706df5fd6b77949d/experiments/upstream-intelligence/18b-intramodule/reproduce.sh)
· [Referência publicada](https://github.com/diegopego/harbour-core/tree/experiment/upstream-18b-intramodule/experiments/upstream-intelligence/18b-intramodule)
