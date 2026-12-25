# Upstream 08 — De onde veio HBGetList_ReadModal

No perfil original de `src/rtl/tgetlist.prg`, o PP entregou
`HBGetList_ReadModal` na sequência **2733**. Bison passou essa
sequência com `IdentName` ao registro, que aceitou a FUNCTION estática
**`HBGETLIST_READMODAL`**, ID 2. Duas junções nativas produziram o
identificador a partir dos três fragmentos abaixo.

| Fragmento | Bytes no valor do PP | Raiz física | Intervalo no arquivo | Cadeia resumida |
| --- | --- | --- | --- | --- |
| `HBGetList` | `[0,9)` | `src/rtl/tgetlist.prg`, linha 71, `CREATE CLASS` | `[2652,2661)` | Raiz 3532, cópias e literais de regras, operandos às junções 7712 e 7713 |
| `_` | `[9,10)` | `include/hbclass.ch`, linha 128, resultado da tradução | `[5563,5564)` | Raiz 179, clone literal 7697, junções 7712 e 7713 |
| `ReadModal` | `[10,19)` | `src/rtl/tgetlist.prg`, linha 78, `METHOD` dentro da classe | `[2754,2763)` | Raiz 3611, cópias e literais de regras, operando direito da junção 7713 |

SHA-256 do PRG
`af249d668369bcf0afaf05b8162337cff5f5fc62268e9ad971700cf08621d160`.
SHA-256 do CH
`2a3ebed7d8a2664ec1715c646c0cdc02b82296d4fb355b6636b5a477c1aef968`.
[Trilha por declaração](results/observations.json) · [Tabela dos dois perfis](results/tgetlist.tsv)

O Codex pode dizer ao programador que, nesse perfil, o nome da FUNCTION
estática que o Harbour gerou usa o nome de `CREATE CLASS`, o sublinhado
da regra compartilhada e a grafia de `ReadModal` na declaração dentro
da classe. A implementação da linha 146 aciona a expansão que recupera
essas duas grafias do PRG. Na consulta inversa, o mesmo sublinhado do
CH contribui uma vez para cada uma de 31 declarações.

## O ponto em que o PP perde a identidade anterior

Na fixture mínima, os primeiros 47 eventos da trilha de origem
coincidem, desconsiderados os marcadores diagnósticos do alocador.
As cópias dos argumentos `Ab` e `C` têm identidades 36 e 37.
`hb_pp_tokenSetValue` encerra a identidade 36 do operando esquerdo
ao reescrever seu valor. `hb_pp_tokenFree` encerra a 37 do operando
direito. Em B, o retorno 7 trazia `AbC` com identidade 0. Em C, o
mesmo retorno traz a identidade nova 38. O código nativo reaproveita
o objeto esquerdo e conserva a ordem de seus valores no buffer. O
observador registra os valores antes da alteração e associa o
resultado a uma identidade depois da liberação do operando direito.

`A + bC` também retorna `AbC` e registra `ABC`. Os intervalos
no PP são `[0,2)` e `[2,3)` para `Ab + C`, e `[0,1)` e
`[1,3)` para `A + bC`. Trocar decomposições ou raízes no avaliador
falha mesmo com grafia reconstruída idêntica. Mudar só `Ab` para
`Xb` ou só `C` para `D` alterou o registro e o símbolo no C
oficial. A declaração direta de `AbC` ficou classificada como simples.
[Hipóteses e gabarito](EXPERIMENTS.md) · [Ciclo de vida observado](results/observations.json)

O avaliador exige operandos vivos, encerramento na ordem
`rewrite` e `free`, identidade crescente e inédita para o resultado,
e igualdade dos bytes antes, depois e no retorno. Identidades
crescentes nas arestas excluem ciclos. O retorno é associado pela
sequência transportada pelo lexer e pelo Bison de 07. Um endereço
reutilizado volta a receber uma identidade inédita. Os dois perfis
reais exerceram o marcador de reuso do 03, sem publicar endereços.
A reescrita de `__pragma` em `hbclass.ch` encerrou separadamente a
identidade 158 e ficou fora das junções. [Patch](join.patch) · [Validação](provenance.py)

## Cadeias, cópias e raízes incompletas

- `A_b + _ + C_d` ocupa `[0,3)`, `[3,4)` e `[4,7)` em `A_b_C_d`.
  Mudar cada argumento isoladamente ou trocar o separador do CH por
  `X` produziu o registro e o C oficial previstos. Os sublinhados
  internos continuaram dentro de seus respectivos fragmentos.
- A fixture `repeat` produziu duas contribuições de `Ab` da mesma
  raiz física, com posições `[0,2)` e `[2,4)`. A inversa conta uma
  declaração e duas contribuições. Na fixture `copy`, DECL copiou a
  identidade 38 já composta e entregou a identidade 40 com as duas raízes.
- Com `-dFRAGMENT=Tail`, a junção produziu `ATail` e o compilador
  registrou `ATAIL`. A coordenada de `A` foi preservada. A cadeia
  de `Tail` termina numa raiz de opção sem coordenada de arquivo.
- No nested de 03/05, o retorno 19 entregou `LeftHit` com dois
  fragmentos em `nested.prg` nos bytes `[77,81)` e `[83,86)`,
  após OUTER e JOIN. Esse retorno do PP tem uso em expressão.
  O registro explícito de `LeftHit` em `functions.ch` é independente.
- O gabarito novo aferiu 27 posições de contribuição, incluindo a
  raiz sem arquivo. O nested adiciona duas posições no fluxo do PP.

## Retorno ao tgetlist

No perfil original, as cadeias de `ReadModal` passam pela expansão na
linha 78 da classe e são usadas pelo PP na implementação da linha 146.
O PPO mostra a FUNCTION com seis parâmetros e o C contém
`HB_FUNC_STATIC( HBGETLIST_READMODAL )`. Com `-undef:HB_COMPAT_C53`,
o PPO mostra a FUNCTION sem parâmetros e o C continua a registrá-la
como estática. A sequência passa a 2318. O fragmento `ReadModal`
vem agora da linha 80, bytes `[2836,2845)`, enquanto a implementação
ativa está na linha 148. No perfil sem C53 saem oito registros,
inclusive `HBGETLIST_GUIREADER`, conferido no C oficial.
A grafia física de `hitTest` é outro exemplo de distinção entre
fragmento, valor expandido e símbolo registrado.

| Perfil | Declarações explícitas | Simples | Compostas completas | Auxiliares sintéticos |
| --- | ---: | ---: | ---: | ---: |
| Original, 07 | 32 | 1 | 0 | 1 |
| Original, 08 | 32 | 1 | 31 | 1 |
| Sem C53, 08 | 24 | 1 | 23 | 1 |

Para cada uma das 31 lacunas antigas, a tabela registra o retorno de
B com identidade 0, os dois eventos de junção em C e as três raízes
validadas. O caso simples `HBGETLIST` conserva o fragmento original.
O auxiliar `(_INITSTATICS00001)` conserva seu registro sintético.
As contagens de tgetlist medem cobertura do fluxo observado. A
exatidão foi aferida por gabarito nas fixtures e em `ReadModal`
nos dois perfis. [Auditoria individual](results/tgetlist.tsv)

## Paridade e regressão

A, B e C coincidiram nos 26 perfis em status, presença, tamanho e
SHA-256 de stdout, stderr, PPO, PPT e C. Os bytes foram comparados
integralmente. B e C também coincidiram byte a byte nos eventos
de retorno do PP, arquivos abertos, opções, entregas ao parser e
tentativas e decisões de registro. O perfil original de tgetlist
teve 9.878 retornos de token e um NULL. As duas rodadas em áreas
vazias produziram resultados idênticos. Os volumes abaixo
desconsideram somente as marcas de reuso do alocador na trilha
de origem.

| Perfil | Junções em C | Eventos de origem B → C | Bytes de origem B → C |
| --- | ---: | ---: | ---: |
| Mínimo `Ab + C` | 1 | 92 → 95 | 1.518 → 1.574 |
| Separador literal | 2 | 94 → 100 | 1.550 → 1.684 |
| tgetlist original | 124 | 35.023 → 35.364 | 794.411 → 808.331 |
| tgetlist sem C53 | 92 | 27.398 → 27.651 | 635.905 → 646.155 |

Os 12 perfis de 07 preservaram as decisões, os tipos, os nomes
registrados e os 19 vínculos físicos do gabarito. Permaneceram
confirmados os controles de chamada com grafia igual, rejeição por
duplicação e unidade inválida, opção sem raiz física, registros
sintéticos e o ramo de `HB_CLP_UNDOC`. O controle de sufixo mantém
`StartUp` no arquivo e no valor do PP, `STARTUP` no IdentName e
`STARTUP$` no registro. A CLI recusou revisão errada, perfil ausente,
aresta removida e identidade trocada. Uma consulta sem correspondência
na unidade parcial manteve a abstenção.
[Repetição](results/repeat.json) · [Comandos](README.md)

## Alcance

O observador cobre a concatenação de KEYWORD do PP oficial e as
arestas de cópia e literal de 07. A prova está vinculada às revisões,
perfis e ocorrências observadas. Coordenadas indisponíveis e outras
reescritas podem deixar o nome parcial ou desconhecido. A inversa
diz onde houve contribuição entre as declarações medidas. Resolução
de chamadas e métodos, impacto fora desse recorte e segurança
de renomeação estão fora do resultado.

O menor teste seguinte é introduzir uma vírgula entre duas ocorrências
da mesma regra de concatenação em uma fixture e usar somente uma delas
em IdentName. A inversa da raiz compartilhada deve contar apenas a
contribuição que chegou ao registro.

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
