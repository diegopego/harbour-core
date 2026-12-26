# Relatório do Ciclo 2 · HBCI 0.3.0

O HBCI instalado percorre inclusões de CH, mostra qual instância de
regra o pré-processador selecionou e explica chamadas que resultam de
expansões. Uma consulta inversa por posição da regra distingue as
unidades que abriram o CH das expansões e chamadas efetivamente
observadas. A análise após uma edição mantém o snapshot anterior
disponível. O caso real de `__clsLockDef` em `tests/clsicast.prg` leva
à regra `CLASS` em `include/hbclass.ch:233`.

A execução usa a base aprovada
`057e5291fcbcbbc1d7535937130f6ce1f75e6078` e o compilador de referência
`harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53`. O observador
registra decisões do PP e do compilador. A CLI valida os bytes, mantém
a proveniência no contexto da geração e publica consultas paginadas.
A configuração declarada por Diego foi GPT-6.2 Sol, Medium, Standard,
sem subagentes. As medições são do ambiente Linux/GCC local.

| Etapa e pergunta | Estado | Implementação e gabarito | Limite demonstrado |
|---|---|---|---|
| 26 · Qual caminho trouxe o CH? | Demonstrada | `includes`; hbnf 99/99, hbmisc 12/12, homônimos em dois perfis, dois caminhos repetidos e candidato prioritário que aparece e desaparece. [Dados](results/26.json) | O conjunto depende das aberturas reais, inclusive tentativas ausentes. Regras pré-carregadas podem ter cadeia própria. |
| 27 · Qual regra estava vigente? | Demonstrada | `rules`; PICK selecionou as duas instâncias em ordem e o PPO conservou PICK após a remoção. A expansão real de CLASS abriu hbclass.ch. [Dados](results/27.json) | A instância padrão embutida pode surgir sem coordenada da definição. |
| 28 · De onde veio a chamada? | Demonstrada | `pp-calls`; oito usos físicos de ft_GCD, três QOut gerados, dois usos nativos de uma captura duplicada e GeneratedCall formada por concatenação. [Dados](results/28.json) | Um intervalo ambíguo fica vazio. A prova de compilação de uma referência externa termina no símbolo. |
| 29 · Quem consumiu a regra editada? | Demonstrada | `pp-origin` e `pp-impact`; três inclusões e duas expansões no perfil padrão. O alternativo ativa a terceira. O snapshot histórico reproduziu as relações anteriores. [Dados](results/29.json) | O digest de um CH aberto invalida todos os três dependentes. A condição inativa limita o efeito observado a duas chamadas. |
| 30 · O recorte é reproduzível em outras famílias? | Demonstrada | Reserva contrib, utils e tests, bytes em CRLF/LF, percurso até hbclass.ch, paridade e paginação. [Dados](results/30.json) | O compilador remove CR no meio de uma linha. Nesse caso a coleta semântica continua e a coordenada fica indisponível. |

## Revisão da Astra

### Abertura de projetos e admissibilidade

| Medida no lote de contrib | Ciclo 1 | Ciclo 2, sem HBC adicional | Ciclo 2, com seis HBCs oferecidos |
|---|---:|---:|---:|
| Projetos descobertos | 74 | 74 | 74 |
| Projetos com PRG aceito | 14 | 15 | 18 |
| Projetos recusados | 59 | 58 | 55 |
| Projetos reservados | 1 | 1 | 1 |
| PRGs descobertos | 301 | 301 | 301 |
| PRGs elegíveis, selecionados e tentados | 146 | 163 | 226 |
| PRGs aceitos | 146 | 163 | 226 |
| PRGs recusados após seleção | 0 | 0 | 0 |
| PRGs excluídos | 155 | 138 | 75 |
| PRGs reaproveitados | 0 | 0 | 0 |
| CHs físicos somados por perfil | 39 | 48 | 91 |
| Participações de CH | 77 | 89 | 257 |

A rodada estendida ofereceu `hbct`, `hbtip`, `hbunix`, `hbssl`,
`hbfship` e `hbxpp`; o hbmk2 escolheu quais carregar. O total de CHs
físicos deduplica dentro do perfil. Um arquivo compartilhado pode
entrar na soma mais de uma vez. Os 55 recusados se distribuem em 49
bloqueios de sintaxe ou ação no gate, cinco projetos sem PRG no
plano Harbour e um HBC fora da busca. [Matriz completa](results/30-batch.json)

| Caso revisto | Evidência e classificação |
|---|---|
| `xhb/xhb.hbc` | O filtro no fim de `libs=hbwin.hbc{allwin}` excedia o subconjunto estrutural aceito. O HBP também usa opções de plataforma e declaração de arquivos para instalação. A revisão por hash do HBP e do HBC, com os pacotes oferecidos, permitiu 42/42 PRGs. |
| `gtwvg/gtwvg.hbc` | `skip={!win}` no HBC e `-stop{!win}` no HBP declaram a incompatibilidade com o perfil Linux. O gate ainda registra a recusa da linha 3 do HBC. Não houve plano Windows verificado. |
| `hbct/hbct.hbp` | O gate recusava `-c=gnu90{linux}` antes de chegar às declarações de instalação. O conteúdo revisado contém `-instfile` e carece de destino de instalação. Foram 17/17 PRGs após aceitar aquele conteúdo por hash. |
| `hbtip/hbtip.hbp` | O plano Linux pediu `hbunix.hbc` e `hbssl.hbc`. A busca do lote inicial não os localizava. Com ambos oferecidos, 18/18. A coleta adicional foi `encqp.prg`. |
| `hbhttpd/hbhttpd.hbp` | A ausência de `hbssl.hbc` na busca é diagnóstico de ambiente do plano. Com o pacote oferecido, 3/3. A indexação de PRG comprova a receita Harbour, com seleção nativa de bibliotecas em aberto. |
| `hbcomio`, `hbgt`, `hbmemio`, `hbpipeio`, `hbtcpio` | Plano sem PRG, com fontes nativos e, conforme o alvo, HBX. O recorte atual classifica esses casos como ausência de unidade Harbour elegível. |

A fonte local de hbmk2 mostra que `-traceonly` desativa a execução
das fases de build que consultam `_HBMK_lDONTEXEC`. O processamento
do descritor também tem caminhos de plugin, expansão de macros,
detecção de dependências e cópia de instalação. Essas rotas justificam
manter a revisão anterior à captura. O teste de plugin desconhecido
continuou recusado antes de executar o hbmk2. A ampliação adotada foi
oferecer HBCs revisados por `-L` em área privada, capturar `-info`
e classificar o aviso nativo de busca ausente. Filtros e macros são
avaliados pelo hbmk2. Abrir o restante do catálogo exige uma frente
própria para confinamento de efeitos, seleção de configurações
auxiliares e verificação nativa. [Regras do gate](../hbci/hbci_runtime/hbmk.py)

### Diretiva de emissão

A receita de `encqp.prg` solicitou gc0 e o compilador iniciou em
gc0. Na linha 47, o callback oficial aceitou `#pragma -gc3`; a
emissão registrou gc3. O índice aceitou a unidade após comparar os
bytes de C, PPO e PPT com o compilador oficial e o observador
desligado. O C tem 13.265 bytes. A comparação dos diagnósticos
normalizou somente o caminho de saída. Um controle adicional registrou
0→3→0 e verificou que o gc2 em um ramo inativo não apareceu como
transição. Um desvio sem cadeia comprovada ou sem paridade continua
sendo uma recusa. [Evidência de emissão](results/30.json)

### Origem física, multiplicidade e edição de CH

O marcador do comando de saída clona o token `ft_GCD`. O passo de
substituição guardava a trilha indireta, mas a projeção antiga só
aceitava um token físico direto. A nova projeção segue cópia e
substituição até a identidade física original, verifica que os bytes
correspondem ao identificador e exige uma localização única para o
evento observado. O comando de saída e a inicialização LOCAL agora
têm posição em `uses`. A matriz incluiu condição, retorno, argumento,
codeblock, comando e tradução. A regra DOUBLE duplicou a chamada,
gerando duas decisões e zero ocorrências físicas nessa linha. A
concatenação em cadeia gerou uma decisão associada à função STATIC,
com uma origem composta. A regra padrão de `?` continuou produzindo
QOut sem grafia física de QOut no PRG. A trilha detalhada revela o
gatilho e a captura `ft_GCD( 6, 9 )`.

O controle de edição de CH, inspirado na consolidação, encaminha uma
variável por referência em uma regra. A edição troca a chamada
gerada em duas unidades ativas no perfil padrão. Uma terceira inclui
o mesmo CH, mas só expande no perfil alternativo. A evidência preserva
marcadores, componentes dos nomes e decisões do compilador para uso
futuro. Os gabaritos PP de desenvolvimento não apresentaram falso
vínculo, coordenada duplicada nem erro de papel. As abstenções nos
casos compostos, duplicados e com CR interior ficaram explícitas.
Esse recorte mede construções testadas. [Gabaritos](GABARITOS.md)

## Reserva, regressão e custo

| Primeira tentativa reservada | Resultado |
|---|---|
| `contrib/hbmlzo/hbmlzo.hbp` | Recusada em `-depkeyhead` na linha 8. O diagnóstico é de admissibilidade, sem prova de biblioteca ausente. |
| `contrib/hbct/showtime.prg` | 1/1 em receita direta adicional. |
| `utils/hbtest/rt_class.prg` | 1/1 em receita direta, com headers observados. |
| `tests/clsicast.prg` | 1/1 em receita direta, com hbclass.ch. A inversa de CLASS na linha 233 observou uma inclusão, quatro expansões, oito chamadas e dez tomadas de referência. |

[Primeira tentativa reservada](results/30-reserved-first.json)

O Make Core preservou 112/112 aceites, 52 CHs físicos, 268 participações
e as contagens de declarações, escopos, referências locais e capturas.
As relações físicas passaram de 6.289 a 6.464 com a recuperação das
capturas de PP. O oráculo operacional preservou homônimos, capturas,
atualidade, história, interrupção, integridade SQLite e as provas
nativas anteriores de Alert. Os ensaios de projetos das etapas 22–25
passaram com os novos resultados esperados de gc3 e ft_GCD. A regressão
histórica repetiu 18 receitas com as ferramentas publicadas no Marco
20. O novo observador passou por cinco receitas de paridade próprias,
incluindo fonte inválido, além das duas verificações de pragma.
[Regressão](results/30-regression.json)

As duas instalações limpas produziram a mesma projeção canônica
e ocuparam 11.370.496 bytes de índice cada no cenário central. A
consulta de 240 ocorrências devolveu sete linhas e 1.394 bytes.
O tempo interno ficou em torno de 5 ms nas duas áreas. O cenário
operacional comparável do Core passou de 46.792.704 para 82.317.312
bytes com a trilha adicional, para três perfis e os contextos
nativos. Os números são pontuais, medidos com processos distintos
e cache de filesystem sem controle de temperatura. A validação
usou prefixos privados e preservou a instalação do operador e
seus índices. Os programas analisados ficaram sem execução.

## Como reproduzir

O exemplo percorre uma chamada gerada até a definição em hbclass.ch
e consulta os consumidores da mesma regra. Execute da raiz do checkout.

```bash
(
  set -euo pipefail
  root=$PWD
  area=$(mktemp -d /tmp/hbci-class.XXXXXXXX)
  trap 'rm -rf -- "$area"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1
  python3 -B experiments/upstream-intelligence/hbci/install.py install \
    --prefix "$area/prefix" --compiler-source "$root"
  hbci() {
    "$area/prefix/bin/hbci" --project "$root" --state-dir "$area/state" --profile cls "$@"
  }
  hbci init --file tests/clsicast.prg -I include
  hbci index
  hbci includes --unit tests/clsicast.prg --header include/hbclass.ch
  hbci pp-calls --unit tests/clsicast.prg --name __clsLockDef --limit 1 > "$area/call.json"
  read -r snapshot node < <(python3 -c 'import json, sys; d=json.load(sys.stdin); print(d["snapshot"], d["rows"][0]["origin"])' < "$area/call.json")
  hbci pp-origin --unit tests/clsicast.prg --node "$node" --expect-snapshot "$snapshot"
  hbci pp-impact --header include/hbclass.ch --line 233 --unit tests/clsicast.prg --limit 3
)
```

```bash
lab=experiments/upstream-intelligence/26-30-preprocessor
"$lab/reproduce.sh" compare
"$lab/reproduce.sh" real-rule
"$lab/reproduce.sh" review
"$lab/reproduce.sh" regression
"$lab/reproduce.sh" historical
for etapa in 22 23 24-reserved 24 25; do
  "$lab/reproduce.sh" "$etapa"
done
```

## Histórico e revisão seguinte

- 26 · [Inclusões contextualizadas](https://github.com/diegopego/harbour-core/commit/5f83c5f5306efdfafca4c1a491f349575b3698d7)
- 27 · [Linha do tempo das regras](https://github.com/diegopego/harbour-core/commit/6b841cc59b8aaa8e69abb2585484747855b660bc)
- 28 · [Chamadas e proveniência](https://github.com/diegopego/harbour-core/commit/299d09f0d7f0c807157a6e9c002810e92da63169)
- 29 · [Origem e impacto por snapshot](https://github.com/diegopego/harbour-core/commit/799da4f0fa5d99ec04ccea83ef89e3c3f30c48f7)
- 30 · [Validação integrada](https://github.com/diegopego/harbour-core/commit/d20ca462e66dd4b4653aee3a4cf7cc1b89e5cd0f)

[Implementação permanente](https://github.com/diegopego/harbour-core/tree/d20ca462e66dd4b4653aee3a4cf7cc1b89e5cd0f/experiments/upstream-intelligence/hbci) · [Testes](https://github.com/diegopego/harbour-core/tree/d20ca462e66dd4b4653aee3a4cf7cc1b89e5cd0f/experiments/upstream-intelligence/hbci/tests) · [Resultados](https://github.com/diegopego/harbour-core/tree/d20ca462e66dd4b4653aee3a4cf7cc1b89e5cd0f/experiments/upstream-intelligence/26-30-preprocessor/results)

A próxima revisão pode usar a trilha de CLASS e o contraste entre
origem física e símbolo emitido para avaliar navegação de classes. A
revisão de escala pode medir o custo de guardar prévias de expansões
em estado persistente. O Ciclo 2 termina na etapa 30.
