# Upstream 15 — Da chamada Harbour à implementação em C

| Uso em `src/rtl/alert.prg` | Identidade Harbour | C gerado e relocação de `alert.o` | Definição e membro selecionado |
| --- | --- | --- | --- |
| 57:21 `hb_ColorIndex()` em `Alert` | PP 115, expressão 7, símbolo 6, slot 5 | Push do slot na linha 141 do C, entrada 43, `R_X86_64_64` em `0xb0` | `HB_FUN_HB_COLORINDEX` em `colorind.c:49`, `libobserved.a(colorind.o)` |
| 80:11 `hb_gtAlert()` em `Alert` | PP 241, expressão 17, símbolo 14, slot 13 | Push do slot na linha 233 do C, entrada 51, `R_X86_64_64` em `0x1b0` | `HB_FUN_HB_GTALERT` em `gtfunc.c:114`, `libobserved.a(gtfunc.o)`. A chamada C a `hb_gtAlert` sai da linha 116 com relocação própria |
| 130:21 `hb_ColorIndex()` em `hb_Alert` | PP 463, expressão 33, símbolo 6, slot 5 | Push do slot na linha 410 do C, entrada 43, mesma relocação em `0xb0` | `HB_FUN_HB_COLORINDEX` em `colorind.c:49`, `libobserved.a(colorind.o)` |
| 153:11 `hb_gtAlert()` em `hb_Alert` | PP 589, expressão 43, símbolo 14, slot 13 | Push do slot na linha 502 do C, entrada 51, mesma relocação em `0x1b0` | `HB_FUN_HB_GTALERT` em `gtfunc.c:114`, `libobserved.a(gtfunc.o)`. A chamada C a `hb_gtAlert` sai da linha 116 com relocação própria |

A ligação temporária de `alert.prg` foi concluída com um driver mínimo. O GNU ld selecionou os dois objetos recompilados com DWARF. O executável dessa unidade ficou sem execução.

## Como os elos foram demonstrados

- O fluxo nativo de chamadas do 13 registra a seleção do mesmo símbolo para os dois usos em cada par. As quatro expressões emitem `HB_P_FUNCTIONSHORT`, sem substituição por outra função ou redução. O estado final de ambos os símbolos tem `pFunc` local ausente. Os quatro intervalos no PRG são `[1356,1369)`, `[2050,2060)`, `[3378,3391)` e `[4072,4082)`, em ordem física, com SHA-256 do arquivo em cada registro.
- `genc.c` percorre a lista nativa em ordem e emite a tabela. O C de A contém os `HB_FUNC_EXTERN` e as inicializações de ponteiro com `HB_FUNCNAME`. O frontend C identifica os ponteiros efetivos, e o pré-processador GCC confirma o resultado. `hb_xvmPushFuncSymbol` usa o mesmo slot dentro de cada função proprietária. A tabela e os índices nativos definem a junção. No ELF, o ponteiro ocupa o byte 16 de cada registro `HB_SYMB` de 32 bytes, o que explica os offsets 176 e 432 na seção `.data.rel`. São dois endereços de tabela compartilhados por quatro ocorrências.
- `HB_FUNCNAME`, `HB_FUNC`, `HB_FUNC_EXTERN` e `HB_FUNC_STATIC` estão registrados pelo pré-processamento de `include/hbdefs.h` nas linhas 1658, 1672, 1673 e 1674. A expansão e o DWARF dos objetos compilados corroboram a invocação física de `HB_FUNC`. Os dois wrappers são funções ELF `GLOBAL DEFAULT`. Os bytes da invocação, o corpo da macro no header e o nome produzido aparecem em campos separados.
- `--trace-symbol` identificou a referência de `alert.o` e a definição de cada membro experimental. O mapa localizou o endereço final de cada símbolo na contribuição daquele membro, e a tabela ELF do executável confirmou o endereço. Os membros `alert.o`, `colorind.o` e `gtfunc.o` do `libhbrtl.a` preexistente ficaram fora da ligação de Alert. Esses membros preexistentes correspondem byte a byte aos objetos do build, sem DWARF. A prova física das definições C refere-se à recompilação experimental.
- Em `gtfunc.c:116:14`, o AST C mostra a chamada de tipo `int (PHB_ITEM, PHB_ITEM, int, int, double)` a `hb_gtAlert`. A relocação `R_X86_64_PLT32` em `.rela.text`, com offset `0x464` na seção alvo, pertence ao intervalo ELF de `HB_FUN_HB_GTALERT`. Para essa referência interna, o mapa confirma a seleção de `libhbrtl.a(gtapi.o)`. O fonte observado em `gtapi.c:1124` implementa a passagem a `HB_GTSELF_ALERT`, que consulta a tabela do driver. A seleção de `gtapi.o` tem identidade de membro. A linha de seu fonte descreve a leitura do checkout e fica fora da prova DWARF do objeto preexistente.

## Controles e cobertura

| Controle | Resultado |
| --- | --- |
| Duas chamadas e `@BridgeProbe()` | Três usos físicos, dois tipos de operação, uma entrada C e uma relocação em `0x30` |
| Archives A e B | O mesmo `bridge.o` selecionou o primeiro provedor em cada ordem. Saídas `151/151/S/909` e `252/252/S/909`, ambas com status 0 |
| Archive removido | Linker retornou 1 com referência indefinida a `HB_FUN_BRIDGEPROBE` |
| `STATIC FUNCTION BridgeProbe()` | A chamada de `local.prg:2:11` resolve para sua declaração na linha 4. O símbolo homônimo é ELF `LOCAL` e a relocação endereça `.text` do próprio objeto |
| `DYNAMIC BridgeAbsent` | A referência em `deferred.prg:4:12` permanece em tabela com `HB_FS_DEFERRED` e ponteiro C nulo. O driver ligou. A referência ficou sem avaliação em execução |
| Auxiliar C `sentinel` | A chamada ao auxiliar está no AST do wrapper. Em `-O3`, o objeto não apresenta símbolo ELF próprio nem relocação para o auxiliar |
| Regressões | `Skipped` na linha 97 do dbedit continua ligado ao STATIC em 367. `Target()` e `@Target()` compartilham declaração com operações distintas. `o:Update()` permanece um envio de mensagem |
| Abstenções | Perfil inexistente, revisão divergente, unidade inexistente ou inválida e integridade falharam nos pontos esperados. Retirar o mapa ou trocar a identidade do fornecedor preservou os elos anteriores e invalidou a seleção |

O gabarito contém sete ocorrências físicas externas, três delas medidas em duas ligações. Houve **10 acertos em 10 casos de uso por ligação** em cada etapa de ocorrência, tabela C, ELF, definição candidata e seleção. Cada etapa teve zero erros, extras, omissões, desconhecidos e abstenções nesse conjunto positivo. Os controles negativos têm resultados próprios na tabela. Na inversa, cada wrapper de Alert tem uma declaração externa no C gerado, duas chamadas e zero referências Harbour. O provedor A tem uma declaração externa, duas chamadas e uma referência.

A cobertura observada de Alert foi 43 ocorrências sintáticas, 40 entradas da tabela e 40 referências ELF por ocorrência, incluindo relocações partilhadas. Três expressões foram reduzidas. Quatro ocorrências têm candidatas C investigadas com proveniência e seleção demonstrada neste recorte. A sondagem do linker para chamadas C internas do wrapper também registra os membros que conseguiu corroborar, em trilha própria.

A e C concordaram em status, presença, tamanho e SHA-256 de stdout, stderr, PPO, PPT e C, com opções Harbour equivalentes. B e C concordaram também no fluxo herdado de PP, registros nativos, variáveis, capturas e chamadas. O controle inválido retornou 1 nas três variantes. Duas rodadas em áreas vazias produziram dados idênticos. O inventário verificou 869 itens ignorados por reprodução, além do checkout visível e do índice. Os hashes retêm as diferenças de conteúdo entre objetos históricos, objetos com depuração e suas projeções sem debug.

## Limites e reprodução

A seleção está demonstrada para o executável construído com a revisão, perfil, opções, ordem e bibliotecas registrados. Na VM, `HB_VM_FUNCUNREF` pode seguir `pDynSym` em uma entrada `HB_FS_DEFERRED`. O observado cobre a representação e a ligação do controle adiado. A escolha de um alvo pela VM durante carregamento, execução, troca de módulos ou despacho pelo driver GT permanece em aberto. Apenas as duas ligações da fixture de sentinela foram executadas.

Para a consolidação do 16 ficam a representação portátil de relocações e mapas em outros formatos de objeto, a política de identidade de builds produzidos fora do checkout e a inclusão de evidência de registro dinâmico quando houver controle de execução autorizado.

Configuração declarada pelo operador **GPT-6.2 Sol · Reasoning effort Medium · Speed Standard · sem subagentes**.

```sh
lab=experiments/upstream-intelligence/15-harbour-c
"$lab/reproduce.sh"
python3 -B "$lab/hbc.py" use src/rtl/alert.prg --profile original --at 80 11 --build alert
python3 -B "$lab/hbc.py" inverse src/rtl/gtfunc.c --line 114 --build alert
```

[Quatro consultas](README.md) · [Base e build](BASE.md) · [Gabarito](EXPERIMENTS.md) · [Resumo](results/summary.json) · [Observações](results/observations.json.gz) · [Manifesto de reprodução](results/repeat.json)
