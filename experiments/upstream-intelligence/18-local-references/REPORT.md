# Relatório do Upstream 18

O ciclo do Upstream 17 passou a resolver declarações LOCAL simples de
funções e procedimentos nomeados, além dos parâmetros formais. Nos dois
PRGs reais, processos novos consultaram a posição e seguiram a inversa
pela identidade devolvida. O compilador oficial instrumentado produziu
todas as evidências positivas do 18 em execuções novas.

## Linha de base e investigação

Antes da instrumentação do 18, a interface de coleta, importação e
consulta do 17 foi executada diretamente sobre `fixtures/identity.prg`
em gc0. A consulta a `3:13` resolveu `FORMAL.X` em `1:18`, com uma
leitura. Em `4:11`, a leitura de `OTHER` retornou geração `atual`,
`binding: desconhecido` e o motivo `sem vínculo observado no recorte`.
Em `observer.patch` do 17, o gancho da lista formal carrega a origem
e o registro após a inserção em `pLocals` exige
`iVarScope == HB_VSCOMP_PARAMETER`. A declaração por `VarDef` entra
sem origem nesse ponto. Mesmo quando o gerador do 17 recebe a expressão
de uma leitura de LOCAL, falta o descritor correspondente na tabela
lateral.

| Ponto nos fontes oficiais | Evidência e vida útil |
| --- | --- |
| [ppcore.c](../../../src/pp/ppcore.c#L363), `hb_pp_tokenFree`, `hb_pp_tokenSetValue` (494), `hb_pp_tokenClone` (514), `hb_pp_readLine` (660) | O gancho do 17 marca o objeto token direto. Troca de valor e liberação descartam a associação. A cópia começa sem origem direta. Linhas com normalização sem mapa direto ficam de fora. |
| [complex.c](../../../src/compiler/complex.c#L513), `hb_comp_yylex`, e [harbour.y](../../../src/compiler/harbour.y#L1143), `VarDef` | A localização do token passa pela pilha nativa do Bison. `ParamList` (371), `Variable` (644), `RefArgument` (785) e `LValue` (880) fornecem as outras origens usadas. A ação de inicialização cria o destino e o valor contém suas próprias expressões. |
| [hbmain.c](../../../src/compiler/hbmain.c#L571), `hb_compVariableAdd` | O objeto entra na lista nativa compartilhada por LOCAL e PARAMETER. O escopo declarado naquele ponto vem do compilador e estabelece a categoria. |
| [hbmain.c](../../../src/compiler/hbmain.c#L685), `hb_compVariableFind` | A busca devolve descritor, slot e escopo. Os geradores `hb_compGenPopVar` (2731), `hb_compGenPushVar` (2811) e `hb_compGenPushVarRef` (2869) usam essa decisão. O contexto e a identidade do descritor distinguem parâmetros, locais e variáveis de blocos. |
| [hbcomp.c](../../../src/compiler/hbcomp.c#L67), `hb_compExprDealloc`, e [hbmain.c](../../../src/compiler/hbmain.c#L1929) | A desalocação aposenta a identidade da expressão. A tabela lateral das variáveis é retirada antes de `hb_compPCodeTraceOptimizer` e durante `hb_compFunctionKill` (1969). O mesmo endereço pode ser reutilizado depois. |
| [hbexprb.c](../../../include/hbexprb.c#L2883), `hb_compExprUseAssign`, `hb_compExprUseOperEq` (4985), `hb_compExprUsePreOp` (5347) | A redução de `x := x + y` pode combinar operações e liberar o nó da leitura. Operadores compostos podem emitir endereço intermediário. Incrementos podem ir direto a opcodes locais. Uma emissão pode comprovar vínculo sem demonstrar todos os papéis físicos. |

O [09](../09-local-bindings/REPORT.md) ajudou a localizar o fim da vida
dos descritores antes da otimização. O [12](../12-codeblock-captures/REPORT.md)
ajudou a interpretar os descritores destacados. O [16](../16-architecture-index/CONTRACT.md)
documenta as fronteiras com a VM. Este spike reutiliza os ganchos e o
ciclo do 17 por delta. O recorte deixa capturas e parâmetros de bloco
fora da prova positiva.

## Matriz de aceitação

| Controle | Resultado nas duas rodadas |
| --- | --- |
| Dois PRGs reais | **Passou.** `dirscan.prg`, `HB_DIRREMOVEALL.CPATH`, declaração `83:17`, oito usos. `wait.prg`, `__WAIT.CKEY`, declaração `52:10`, cinco usos. O segundo PRG foi reservado até a implementação já resolver o primeiro e as fixtures. A primeira execução reservada passou sem ajustes. |
| Identidade | **Passou.** Seis declarações distintas em gc0 e gc3, incluindo o formal X e a LOCAL X em proprietários distintos, leitura com variação de caixa, três LOCAL na mesma linha e `UNUSED` com zero usos observados. |
| Inicialização e atribuição | **Passou.** Em `identity.prg`, X em `7:10` tem inicialização separada e SEED é lida em `7:15`. Em `9:4` a ocorrência é W, em `9:17` é R. A inversa mantém as posições individuais. |
| Limites | **Passou.** Incremento, captura, homônimo de bloco e expansão de CH tiveram abstenções seguras nas posições esperadas. O compilador aceitou o parâmetro de bloco homônimo. A passagem de endereço teve A, e a composta manteve seu vínculo com U. A tabela abaixo detalha os casos. |
| Edição de LOCAL | **Passou.** X mudou de `7:10` para `9:10`, com quatro e cinco usos nas respectivas gerações. Antes de atualizar, revisão desatualizada. O ID antigo se absteve no presente e devolveu os quatro usos quando consultado explicitamente como histórico. |
| Troca de vínculo | **Passou.** `switch.prg:3:11` manteve o mesmo intervalo físico entre revisões válidas. O vínculo mudou de PARAMETER `1:22` para LOCAL `2:10`, com nova identidade. O histórico manteve o parâmetro. |
| Perfis e paridade | **Passou.** Três perfis ativos causaram abstenção sem seletor. O define `EXTRA` acrescentou a leitura esperada. Em 12 receitas, status, stdout, stderr e bytes C/PPO/PPT coincidiram entre oficial, instrumentado desligado e ligado. O erro E0020 teve status 1 e os mesmos PPO/PPT. Tabelas Bison e 113 códigos de token coincidiram. |
| Regressão integrada | **Passou.** Os parâmetros em `dirscan.prg:76:53` e `wait.prg:56:15` mantiveram os destinos e as inversas. O CH prioritário novo e a edição do CH invalidaram a geração. Truncamento, fluxo misturado, ID pendente, origem inválida, erro de sintaxe, `/dev/full`, TSV v1 e banco v17 acionaram os diagnósticos esperados. A interrupção antes do commit preservou o ponteiro anterior. A coleta atrasada foi rejeitada, inclusive para a mesma revisão. Reimportação idempotente e unidade independente preservadas. |
| Repetibilidade | **Passou.** Duas áreas limpas produziram a mesma projeção lógica. SQLite `integrity_check=ok` e `foreign_key_check` vazio. Inventário visível e ignorado, estado Git e índice idênticos antes e depois. Um evento de vínculo duplicado por injeção de teste deixou dois eventos auditáveis em uma única ocorrência. |

## Demonstração e limites da amostra

O teste usa receita direta `harbour PRG -m -n -q0 -gc0 -i<include>`,
com regras embutidas, defines fixos de data/hora e saídas C/PPO/PPT locais.
Trata-se da chamada direta registrada pelo perfil. A configuração completa
de outros chamadores do build permanece fora do ensaio.

| Consulta em PRG real | Declaração comprovada | Inversa em outro processo |
| --- | --- | --- |
| `dirscan.prg:90:30` (R) | `HB_DIRREMOVEALL.CPATH`, LOCAL `83:17` | `86:7 W`, `87:24 R`, `88:24 R`, `90:7 W`, `90:30 R`, `91:41 R`, `94:38 R`, `99:22 R` |
| `wait.prg:77:11` (R) | `__WAIT.CKEY`, LOCAL `52:10` | `65:10 W`, `66:18 R`, `67:20 R`, `69:13 W`, `77:11 R` |

No recorte obrigatório, por rodada, foram verificadas **19/19 declarações,
43/43 usos distintos e 3/3 inicializações previstas**. O denominador
conta os casos escolhidos por perfil e revisão. São 6 declarações e
10 usos em cada modo de `identity.prg`, 4 declarações e 16 usos nos
dois PRGs reais somando locais e parâmetros, 1 declaração e 5 usos
na edição e 2 declarações e 2 usos na troca. A contagem de inicializações
vem de `identity.prg` nos dois modos e da revisão editada em gc0.
Dentro desses gabaritos foram zero falsos vínculos, usos esperados
ausentes, acessos incorretos e duplicações. As duas passagens pela mesma
amostra testam repetibilidade.

| Fronteira em `limits.prg` | Evidência em gc0 e gc3 |
| --- | --- |
| `x++` em `5:4` | Vínculo desconhecido, com expressão sem resolução observada. |
| `x += seed` em `6:4` | Vínculo comprovado com `4:10`, papel U. O gerador observou endereço intermediário, insuficiente para classificar o papel completo. |
| `@x` em `7:23` | Vínculo comprovado com `4:10`, papel A. Efeito do chamado indeterminado. |
| Captura em `8:13` | Resolução fora do recorte. |
| Parâmetro de bloco `9:13` e uso `9:17` | Declaração fora da cobertura, uso com resolução fora do recorte. Ambos excluídos da inversa da LOCAL externa. |
| Expansão de `TOUCH` em `10:4` | Sem vínculo físico. O observador registrou expressões sem origem na unidade. |
| `RETURN x` em `11:11` | Vínculo comprovado com `4:10`, papel R. |

A fronteira tem oito posições por modo, com três vínculos comprovados
por modo, dos quais um tem acesso U, e cinco abstenções por modo. Os
gabaritos e o caso de erro estão versionados. As quatro linhas em
[examples.jsonl](results/examples.jsonl) mostram a resposta compacta
para a LOCAL real de `wait.prg`, a abstenção por incremento, o vínculo
com acesso U e a inversa vazia de `UNUSED`, nessa ordem. Os únicos
ajustes nos exemplos são as substituições de caminhos por `$ROOT` e
`$AREA`.

## Medições

Intervalos mínimo–máximo das duas rodadas. Coleta e ingestão têm relógios
do fluxo. `at` e `refs` incluem a inicialização do processo Python,
leitura de SQLite, revalidação e serialização. Bytes são da saída
original. Os tempos abrangem apenas a amostra abaixo.

| Caso | Coleta (ms) | Ingestão (ms) | `at` (ms / bytes) | `refs` (ms / bytes) |
| --- | ---: | ---: | ---: | ---: |
| `dirscan.prg`, LOCAL CPATH | 1,79–1,93 | 9,71–10,86 | 37,31–91,80 / 2.744 | 37,62–62,41 / 2.459 |
| `wait.prg`, LOCAL CKEY | 1,66–1,75 | 7,50–8,59 | 37,54–69,90 / 2.009 | 38,12–72,82 / 1.728 |
| `identity.prg` gc0, LOCAL X | 1,36–1,87 | 5,37–8,10 | 38,08–42,94 / 1.605 | 36,94–44,32 / 1.400 |
| Edição de `identity.prg` gc0 | 1,06–1,21 | 5,33–5,67 | 36,76–44,59 / 1.790 | 35,19–41,86 / 1.583 |

Build de 10,40 a 10,87 s, incluindo compilador oficial e instrumentado.
Os fluxos de coleta dos dois PRGs reais tiveram 43.830 e 41.920 bytes.
No ponto de medição após a bateria de regressão herdada, o SQLite tinha
196.608 bytes e os fluxos somavam 118.477 a 118.495 bytes. As evidências
incluem as ferramentas, os hashes dos produtos, as decisões dos controles
de fronteira e os tempos por rodada.

## Proveniência e conclusão

Base publicada do 17 conferida no fork em
`13419d33652dae8986913f7ae25417697c13a536`. Os fontes oficiais foram
conferidos contra harbour/core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. A coleta observou o checkout
por referência. Configuração declarada pelo operador: GPT-6.2 Sol,
reasoning effort Medium, speed Standard, sem subagentes. Ausência de
`AGENTS.md` aplicável.

O Codex pode indicar a declaração de uma ocorrência comprovada, mostrar
os usos observados na revisão revalidada e distinguir o endereço passado
do efeito de uma chamada. A cobertura parcial é a limitação decisiva:
o compilador pode resolver ou reescrever uma operação sem produzir um
evento que conserve a posição física. Uma inversa vazia só informa que
aquela coleta registrou zero usos.

[Procedimento](README.md) · [Contrato](CONTRACT.md) · [Gabaritos](GABARITOS.md)
· [Testes](test_local.py) · [Medições e paridade](results/evidence.json)
· [SHA-256 da projeção](results/projection.sha256)
