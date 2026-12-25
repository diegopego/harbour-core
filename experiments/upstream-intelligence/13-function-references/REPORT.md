# Upstream 13 — chamadas diretas e referências a funções

**Sim.** O Harbour associou `Skipped()` em `src/rtl/dbedit.prg:97:36`
à `STATIC FUNCTION Skipped` em `367:17`. O identificador chegou do
parser na sequência 249 e foi preservado na expressão 18. Dentro do
quadro 1 do bloco, o compilador selecionou o objeto `HB_HSYMBOL` 16
no evento 87, com `pFunc` nulo, e emitiu `HB_P_FUNCTIONSHORT` no 88.
O registro escreveu a função aceita 4 no mesmo símbolo no evento 453.
A leitura final do símbolo confirmou essa associação no evento 513.
[Observações](results/observations.json)

| Uso físico em dbedit.prg | Intervalo de bytes | Proprietário lexical | Bloco | Expressão / símbolo | Declaração |
| --- | --- | --- | --- | --- | --- |
| Skipped 97:36 | [3952,3959) | dbEdit | 1, aberto em 97:25 | 18 / 16 | 367:17, ID 4 |
| CallUser 212:26 | [7650,7658) | dbEdit | — | 56 / 35 | 288:17, ID 2 |
| CallUser 274:26 | [9650,9658) | dbEdit | — | 65 / 35 | 288:17, ID 2 |
| IsDbEmpty 295:28 | [10230,10239) | CallUser | — | 67 / 62 | 362:17, ID 3 |
| IsDbEmpty 312:37 | [11034,11043) | CallUser | — | 74 / 62 | 362:17, ID 3 |

Os cinco usos emitiram chamadas de expressão antes da associação local.
A grafia do comentário em 285 ficou fora do fluxo de ocorrências. O
código de `dbEdit` constrói o bloco onde a chamada foi gerada. O
instante em que esse bloco será avaliado fica em aberto. Na linha 97,
o argumento `nRecs` usa o parâmetro do próprio bloco (97:28) e
`lAppend` captura o LOCAL de `dbEdit` (67:23). Os parâmetros
formais de `Skipped` (367:26 e 367:33) têm identidades próprias.

## Chamadas e tomada de referência

Em `Eval( @Target(), 2 )`, a sintaxe de `Target` criou a expressão 1
(evento 3). `hb_compCheckPassByRef` vinculou a expressão 2 à 1
(evento 4) e liberou a 1 (evento 5). O símbolo 3 foi criado no
evento 8, selecionado com `pFunc` nulo no 9 e empilhado via
`HB_P_PUSHSYMNEAR` no 10. O registro da STATIC associou o símbolo
à função 2 no evento 53. O evento 68 confirmou o mesmo destino no
fim da unidade. A referência foi contada uma vez.

O construtor oficial transformou `Eval` num envio de mensagem.
Esse é o primeiro elo em que a previsão de chamada direta para
`Eval` foi refutada. A observação termina no envio, fora do recorte
de despacho. O executável oficial da fixture produziu `21`. A
versão que troca apenas `Target` por `Other_` em 5:19 manteve os
outros vínculos aferidos, associou a chamada editada à STATIC de
16:17 e produziu `48`.

As duas ocorrências da linha 3 têm expressões independentes e
chegam ao mesmo símbolo. Trocá-las no registro sintático provocou
duas abstenções, pois a sequência transportada para a seleção era
outra. Em `Wrap( Target( 0 ) )`, a seleção de `Wrap` precedeu a
seleção e emissão da chamada interna, e a invocação externa veio
depois. `Target( 0 )` em 6:4 emitiu `HB_P_DOSHORT`, com retorno
descartado. A chamada recursiva em 12:14 e a chamada em `Later`
(23:11) selecionaram o símbolo com a associação já instalada.
Remover o evento 53 fez a referência antecipada e as sete chamadas
de `Target` perderem a confirmação de destino.

## Símbolos e proveniência

A identidade vem da sequência que Bison entregou a `FunIdentCall`,
da expressão viva e do objeto que a própria busca do gerador
selecionou. O compilador registra criação, categoria nativa
`iFunc`, posição e escopo do símbolo quando disponíveis. Para
chamadas diretas, `hb_compGenPushFunCall` empilha o símbolo e o
consumidor em `hbexprb.c` emite a invocação. Referências usam o
caminho de `hb_compGenPushFunRef` até o gerador comum de símbolo.
O caminho `hb_compGenPushFunSym` de `HB_ET_FUNNAME` também empilha
símbolos e fica fora da contagem de invocações sem uma expressão
de chamada instrumentada.

Cada atribuição de `pFunc` tem um ponto de observação. Associações
explícitas passam por `hb_compRegisterFunc` e reutilizam o ID do
registro aceito no Upstream 07. O observador também registra
`ANNOUNCE` e auxiliares de inicialização, que ficam fora do vínculo
com uma declaração explícita. A leitura final ocorre antes da
liberação de funções e símbolos. Os endereços são usados somente
na observação local dos objetos vivos. O resultado publicado
contém IDs locais. `HB_FS_USED` aparece em seleções de chamadas e
referências. A prova da invocação vem do consumidor que emitiu a
operação correspondente.

Em `other.prg`, `JOIN( Tar, get )` tem origem física composta em
5:17 e 5:22. O PP entregou `Target`, o lexer entregou `TARGET` e
o gerador selecionou `TARGET`. A STATIC alvo é da própria unidade
(7:17). As duas unidades chegaram aos mesmos valores numéricos
para os IDs de símbolo e declaração homônimos, sob revisões
distintas. A CLI recusou a revisão da outra unidade. A mensagem
`o:Target()` ficou fora dos resultados de chamada direta.
`Missing()` selecionou um símbolo com `pFunc` nulo até a leitura
final. Isso sustenta apenas o estado local observado.

A fixture parcial preservou `Tar` em 3:17 e uma lacuna de origem
física para `get`, vindo de `-dFRAGMENT=get`. O vínculo nativo
chegou à declaração de 5:17. Em `optimized.prg`, `Subs`
chegou como `SUBS` no lexer e `SUBSTR` no símbolo emitido.
`Len( "abc" )` foi reduzida a outra expressão sem emissão de
chamada. `Array( 1 )` emitiu chamada no perfil original e
`HB_P_ARRAYDIM` sem selecionar símbolo de chamada no perfil `-ko`.

## Cobertura e validação

| Unidade e perfil | Ocorrências | Expressões | Símbolos criados / selecionados | Eventos de emissão | Chamadas / referências | Usos ligados / declarações distintas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| direct, original | 13 | 14 | 8 / 5 | 24 | 11 / 1 | 10 / 3 |
| direct, editado | 13 | 14 | 8 / 6 | 24 | 11 / 1 | 10 / 4 |
| other | 2 | 2 | 4 / 2 | 4 | 2 / 0 | 1 / 1 |
| partial, raiz-opcao | 1 | 1 | 2 / 1 | 2 | 1 / 0 | 1 / 1 |
| optimized, original | 4 | 4 | 5 / 3 | 6 | 3 / 0 | 0 / 0 |
| optimized, extopt | 4 | 4 | 4 / 2 | 5 | 2 / 0 | 0 / 0 |
| invalid | 1 | 1 | 2 / 1 | 2 | 0 / 0 | 0 / 0 |
| nested e outer-param, cada | 0 | 0 | 1 / 0 | 0 | 0 / 0 | 0 / 0 |
| dbedit, cobertura da unidade | 106 | 106 | 75 / 40 | 206 | 103 / 0 | 5 / 3 |
| tgetlist, cobertura da unidade | 203 | 236 | 210 / 79 | 392 | 163 / 33 | 32 / 32 |

Os eventos de emissão somam seleções e operações observadas. A
unidade inválida conserva os eventos intermediários e a CLI recusa o
vínculo. O gabarito principal deu **31 acertos, duas abstenções,
zero erros, zero omissões e zero extras no recorte aferido**.
Cada perfil de `direct.prg` teve 12 acertos e uma abstenção para
`Eval`. `other.prg` teve dois acertos e `dbedit.prg` teve cinco.
Em `dbedit.prg`, das outras 101 ocorrências, 98 emitiram chamadas
com símbolo sem definição local comprovada e três foram reescritas
no construtor. O alcance além das cinco ocorrências é de cobertura.

A, B e C coincidiram em **11 perfis** no status e na presença, no
tamanho, nos hashes SHA-256 e nos bytes de stdout, stderr, PPO,
PPT e C. Os retornos do PP e os registros de lexer, funções,
variáveis, STATICs, blocos e chaves coincidiram em B e C. A trilha
de origens desconsiderou apenas o marcador herdado de reutilização
do alocador. O avaliador herdado esperava um arquivo de trilha de
variáveis na fixture inválida que não produz nenhum evento desse
tipo. O coletor do 13 lê a ausência como fluxo vazio para decodificar
o caso e verifica separadamente presença e bytes em B/C. Os canais
públicos das variantes continuaram idênticos.

As duas rodadas produziram resultados idênticos. Foram conferidos
869 arquivos ignorados. A regressão manteve os vínculos de
`nRecs` e `lAppend`, o descritor no bloco externo da fixture
`nested`, a abstenção de `outer-param` com E0005 e os três
fragmentos da declaração de `HBGetList_ReadModal` do Upstream 08.
[Resultados](results/observations.json) · [Repetição](results/repeat.json)

## Limites e reprodução

A prova termina no compilador e na unidade observada. Chamadas
entre módulos, alvos do linker ou da VM, despacho de mensagens,
macros e segurança de renomeação ficam fora do alcance. O caminho
`DO Nome` passa por ações distintas de `FunIdentCall`. Cópias de
expressões ou passagens que percam a identidade antes da geração
ficam em abstenção. Em blocos curtos, o proprietário lexical vem
da ação sintática e o bloco de uso é confirmado na geração. Se a
geração for suprimida, pode faltar a evidência do quadro. O menor
teste seguinte é uma chamada direta em bloco estendido, para
conferir a identidade no corpo gerado antes da cópia. O teste de
`HB_P_PLUSEQ` permanece pendente.

Configuração declarada pelo operador — **GPT-6.2 Sol**, reasoning
effort **Medium**, speed **Standard**, **sem subagentes**.

```bash
lab=experiments/upstream-intelligence/13-function-references
"$lab/reproduce.sh"
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original target 97 36
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original uses 4
python3 -B "$lab/hbref.py" direct.prg original target 2 25
```

[Base e ambiente](BASE.md) · [Consultas](README.md) · [Gabarito](EXPERIMENTS.md)
