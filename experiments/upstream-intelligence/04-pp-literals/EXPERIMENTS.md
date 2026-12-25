# Previsões registradas antes da execução

O gabarito independente dos 34 alvos reutiliza os intervalos e a ordem
fixados manualmente no [Upstream 03](../03-pp-trace/fixtures/gabarito.json).
A referência de 25 origens e nove abstenções é comparada caso a caso
com os [dados publicados](../03-pp-trace/results/observations.json).
A avaliação de 04 espera identidade direta em `diretas`, cópia de
argumento nos demais intervalos PRG recuperáveis e literal nas seis
posições abaixo. As demais atribuições devem ser preservadas.

| Caso ou perfil | Posição da chamada no caso (base 1) | Origem esperada |
| --- | ---: | --- |
| `unit_a.prg` e `unit_b.prg`, sem REPEAT | 2 | `profile.ch [138,146)`, RightHit |
| `unit_a.prg` e `unit_b.prg`, REPEAT | 3 | `profile.ch [73,80)`, LeftHit |
| `nested` | 2 | `nested.ch [117,121)`, Tick |
| `survivor` | 1 | `survivor.prg [77,81)`, Tick, cópia de argumento |
| `survivor` | 2 | `survivor.ch [75,79)`, Tick, literal |
| `nested` | 1 | Desconhecida. Reescrita por concatenação. |
| `cr-interno` | 1 e 2 | Desconhecidas. A linha perdeu correspondência com os bytes físicos. |
| `twice`, fora da matriz | 1, 2, 3, 4 | `twice.prg [75,79)`, `twice.ch [39,43)`, `twice.prg [91,95)`, `twice.ch [39,43)` |
| Buffer sem nome, fora da matriz | 1 | Desconhecida. A regra tem identidade, mas não vem de arquivo. |

A primeira variante testa se o token físico permanece na lista de
resultado da tradução e se uma única aresta em `hb_pp_patternStuff`
permite chegar a ele. Se a aresta existir sem a raiz física, será
necessário demonstrar onde a identidade se perde antes de testar outro
ponto. A análise aceita abstinência quando o retorno perdeu identidade
ou a raiz carece de coordenada. Um vínculo incorreto, ganho fora das
seis posições ou alteração das 25 posições refuta a previsão. Uma
falha de paridade pública ou quebra de ciclo de vida invalida a variante.
A troca dos vínculos iguais de survivor deve contar exatamente dois erros.

## Previsão inversa e mutações isoladas

Cada edição parte dos bytes originais. `T/L/R` são os marcadores
emitidos pelas implementações de Tick, LeftHit e RightHit. Para o CH
compartilhado, cada linha é uma única mudança aplicada à mesma entrada
materializada para as quatro combinações. Os dois intervalos ativos e
os argumentos são distintos embora possam ter a mesma grafia.

| Edição | A sem REPEAT | B sem REPEAT | A REPEAT | B REPEAT |
| --- | --- | --- | --- | --- |
| Nenhuma | TR | TR | TTL | TTL |
| `profile.ch [138,146)` → LeftHit | TL | TL | TTL | TTL |
| `profile.ch [73,80)` → RightHit | TR | TR | TTR | TTR |
| `unit_a.prg [77,81)` → LeftHit | LR | TR | LLL | TTL |

Para `profile.ch [138,146)`, a contagem inversa prevista é 1/1/0/0
na ordem da tabela. Para `[73,80)`, 0/0/1/1. Para o argumento de A,
1/0/2/0. São cobertos apenas estes dois PRGs e duas listas de defines
na consulta de `profile.ch`. Outras unidades ou perfis ficam sem cobertura.

Em survivor, editar o PRG dá LT e editar o CH dá TL. Em twice, a base
é TTTT, editar o CH dá TLTL e editar o primeiro ou o segundo argumento
dá LTTT ou TTLT, respectivamente. Uma mudança fora das posições
previstas ou divergência entre PP, C emitido e execução refuta o vínculo.

A avaliação recebe a trilha após fechar cada processo da sonda e
confere bytes em intervalos já ligados por IDs. Os executáveis da
sonda recebem apenas a entrada, a configuração do PP e caminhos de
saída. O controle em memória usa a mesma API de consumo com
`hb_pp_inBuffer`, sem nome nem arquivo físico. As 41 edições de 03
permanecem como regressões. Dois diretórios temporários independentes
devem produzir as mesmas evidências determinísticas.
