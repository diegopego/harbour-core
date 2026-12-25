# Upstream 04 — Qual chamada veio do CH e quem seria afetado por uma edição?

Em survivor, o segundo `Tick` entregue na expressão expandida veio de
`survivor.ch [75,79)`. O primeiro veio do argumento em
`survivor.prg [77,81)`. No CH compartilhado, editar `LeftHit` em
`profile.ch [73,80)` afeta uma chamada de `unit_a.prg` e uma de
`unit_b.prg` com `REPEAT`. Editar `RightHit` em `[138,146)` afeta
uma chamada por unidade no perfil sem `REPEAT`. Cada edição deixou
intactos os dois perfis inativos observados para aquele intervalo.
[Ocorrências e mutações](results/observations.json)

> Diego, na revisão de `profile.ch` com SHA-256
> `331a713e0f7ff56d5d7cf3ad386f6de5a34aa9eeab1271ec2ba5b44e3baa3df7`,
> o intervalo de bytes `[73,80)` contém `LeftHit`. O PP entregou
> uma chamada desse literal em cada um de `unit_a.prg` e `unit_b.prg`
> com `REPEAT`, ambas na sequência 32. Sem `REPEAT` a contagem foi
> zero nas duas unidades. Trocar esse intervalo por `RightHit` fez a
> execução passar de `TTL` para `TTR` nos dois perfis ativos.
> Outras unidades, perfis e revisões ficam fora dessa evidência.

## Referência, previsão e resultado

A etapa inicial reproduziu as 14 combinações do Upstream 03. Comparou
cada intervalo e cada abstenção com os dados publicados antes de
avaliar a variante nova. A previsão fixada em `EXPERIMENTS.md` era
preservar as 25 origens e recuperar seis literais. O resultado foi
31 atribuições corretas em 34 ocorrências, três desconhecidas e
zero erros, extras ou regressões. [Previsões](EXPERIMENTS.md) · [Dados](results/observations.json)

| Variante | Certas | Erradas | Desconhecidas | Extras | Regressões sobre 03 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Física de 03 | 25 | 0 | 9 | 0 | 0 |
| Física com a aresta do literal | 31 | 0 | 3 | 0 | 0 |

Os seis ganhos foram quatro ocorrências dos dois intervalos de
`profile.ch`, uma de `nested.ch` e uma de `survivor.ch`.
O primeiro ponto testado, após `hb_pp_tokenClone(pResultPattern)`
em `hb_pp_patternStuff`, mostrou continuidade até a identidade física
já registrada em 03. Na criação das traduções, `hb_pp_ruleNew`
retém a lista de resultado recebida. A observação nova liga o token
de definição ao clone antes do avanço de ponteiro. Para os literais
medidos, o token da regra conservou a identidade da leitura e o primeiro
patch bastou. [Patch](literal.patch)

O verificador distingue raiz física direta, arestas de cópia de
argumento e arestas de literal. Cada saída usa a sequência do fluxo
público e IDs locais ao processo. As arestas exigem uma fonte viva e
um destino novo. A liberação e a reescrita invalidam a identidade
corrente. A variante observou 166 eventos de reuso de endereço na
matriz sem dependência do endereço para a consulta. Os dados publicam
IDs e o hash dos bytes de cada arquivo, com checagem dos bytes do
intervalo depois que a cadeia é estabelecida.

| Survivor, base TT | Origem física | Evidência na trilha da variante | Execução após editar só esse intervalo |
| --- | --- | --- | --- |
| `Tick`, sequência 20 | `survivor.prg [77,81)` | ID 18 → 20 → 25, cópias nas expansões 1 e 2 | LT |
| `Tick`, sequência 24 | `survivor.ch [75,79)` | ID 11 → 28, clone literal na expansão 2 | TL |

A troca deliberada dos dois vínculos de survivor marcou dois erros
em duas posições, com `Tick` idêntico no fluxo público.

## Controle compartilhado e duas invocações

Cada mutação do CH foi materializada uma vez, e o mesmo arquivo foi
lido pelos quatro builds da edição. A tabela mostra os resultados
medidos no PP, no C emitido e na execução.

| Edição isolada | A sem REPEAT | B sem REPEAT | A REPEAT | B REPEAT |
| --- | --- | --- | --- | --- |
| Base | TR | TR | TTL | TTL |
| `profile.ch [138,146)` → LeftHit | TL | TL | TTL | TTL |
| `profile.ch [73,80)` → RightHit | TR | TR | TTR | TTR |
| `unit_a.prg [77,81)` → LeftHit | LR | TR | LLL | TTL |

Em A com `REPEAT`, a sequência 21 e a sequência 27 têm a mesma
origem física de argumento. Em B, os bytes do PRG têm o mesmo SHA-256
que os de A. Os caminhos e os resultados de mutação separam as
unidades. A consulta inversa usa caminho relativo completo, revisão
do conteúdo e intervalo, e produz contagens por unidade e perfil.

A fixture `twice` entregou dois clones do mesmo literal do CH,
nas sequências 24 e 34. As duas instâncias do argumento têm a mesma
grafia que o literal. Editar `twice.ch [39,43)` mudou `TTTT` para
`TLTL`. Editar `twice.prg [75,79)` deu `LTTT`, e editar
`[91,95)` deu `TTLT`. Esses quatro alvos ficam fora dos 34.
O controle por `hb_pp_inBuffer` mostrou uma aresta literal viva e
uma raiz sem coordenada física, com abstenção. [Fixture](fixtures/twice.prg) · [Dados](results/observations.json)

## Validação e volume de eventos

As duas variantes apresentaram os mesmos tokens públicos, PPO, PPT,
diagnósticos e status que a sonda oficial nas 14 combinações, na
fixture adicional, no buffer e no erro de include. O erro teve
status 1 nos três modos e apareceu no stdout da sonda. Os hashes
públicos e do compilador na matriz também coincidiram com os
publicados em 03. O compilador oficial local, em processo e ligação
independentes, confirmou o C emitido e a execução das 41 mutações de
regressão e das três novas edições de twice. O C e a VM rodaram sem
os objetos da sonda.

| Conjunto | Física de 03 | Variante literal | Incremento |
| --- | ---: | ---: | ---: |
| Matriz de 14 combinações | 3.397 eventos / 52.060 bytes | 3.413 eventos / 52.256 bytes | 16 eventos / 196 bytes |
| Twice, buffer e erro de include | 267 eventos / 3.992 bytes | 274 eventos / 4.068 bytes | 7 eventos / 76 bytes |

Na matriz, oito arestas literais geraram oito liberações adicionais
observadas. Seis arestas chegam aos alvos novos e as demais passam
por identificadores intermediários das regras aninhadas. Duas
execuções completas em áreas vazias produziram o mesmo JSON byte a
byte, incluindo o hash e o volume das trilhas de cada configuração.
O verificador confirmou a integridade do checkout, do índice e dos
869 arquivos ignorados em ambas. A medição cobre volume de eventos.
[Manifesto da repetição](results/repeat.json)

## Limites

Em `nested` sequência 19, o retorno perdeu a identidade pela
reescrita da concatenação, registrada no PPT oficial e na trilha de
invalidação. Em `cr-interno` sequências 22 e 26, as arestas de
argumento sobreviveram. O observador físico de 03 recusou a linha
normalizada como fonte de coordenadas. As três posições permaneceram
desconhecidas. A variante é de uma sonda externa, com IDs locais e
um estado ativo por processo. Os resultados cobrem identificadores
simples, regras e perfis da matriz e dos controles. A consulta
inversa conta apenas as ocorrências avaliadas.

Durante a montagem, um cabeçalho incorreto do patch impediu a
aplicação. A correção foi gerar o diff a partir do fonte intermediário
com os patches de 03, reaplicado com fuzz zero. A primeira bateria de
mutações compartilhadas também encontrou um diretório de build já
existente. O reprodutor agora descarta os produtos do build temporário
entre perfis sobre o mesmo CH editado. O menor teste seguinte é um
literal de CH que passe a ser argumento de outra tradução, exigindo
uma cadeia literal → cópia até o retorno.

Configuração declarada pelo operador — GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes. [Base e proveniência](BASE.md)
