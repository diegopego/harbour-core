# Consultas de manutenção em Harbour

## 80J · ABI 10

`"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg hb_FNameExtSetDef`

[Preparação, exemplo testado, resultado e custo](../80f-80j-native-authority/USAGE.md). A consulta é estática e parcial. A VM privada e a coleta de declarações não integram a instalação. Permanecem bloqueados registro de classes, fluxo, efeitos e edição.

O cliente experimental Linux usa `hb_processRun()` de Harbour Core.
A chamada captura stdout, stderr e código de saída em separado.
O decodificador `hb_jsonDecode()` retorna o objeto e o número de
bytes consumidos. O cliente confere `hbci.call-graph` versão 1 e
fixa o snapshot corrente em cada página subsequente. Os argumentos são
passados pelo decodificador de argumentos de Harbour em Unix.
Aspas e barras invertidas internas são escapadas para esse decodificador.

Compile no checkout Harbour com as bibliotecas Core disponíveis.

```bash
lab=experiments/upstream-intelligence/51-55-calls
area=$(mktemp -d /tmp/hbci-harbour.XXXXXXXX)
bin/linux/gcc/hbmk2 "$lab/client.prg" "-o$area/client" -gtcgi -quiet -w3 -es2
```

Com `hbci`, `project` e `state` apontando para o executável instalado,
a raiz da aplicação e a área de estado externa, abra o perfil `app`
criado pelo roteiro de [CLI](../hbci/ADOPTION.md).

```bash
"$area/client" "$hbci" "$project" "$state" app callees Walk 5
"$area/client" "$hbci" "$project" "$state" app callers Common 5
```

Para investigar o impacto local de uma mudança em Common, passe
`impact Common 5`. As mesmas perguntas estão no
[guia para Codex](../hbci/AGENTS-HBCI.md).

O JSON agregado preserva raiz, snapshot, sinal de truncamento,
relacionamentos, IDs de caminho e detalhes de todas as páginas.
O código 3 indica símbolo desconhecido, 4 indica estado incompatível com
a leitura corrente, 5 indica protocolo ou página inválidos e 6 indica
falha do processo instalado. Uma falha de execução inclui stderr.
O exemplo consulta por nome e seleciona projetos já indexados.
A CLI oferece também IDs, histórico e contexto de link. O demonstrador
acumula páginas em memória e usa o limite de percurso da CLI.
A compilação de uma receita direta admite espaços nos caminhos.
A captura Make observada ainda requer área de estado sem espaços.
O teste separa essa restrição da validação de transporte byte a byte
de aspas, barras invertidas, espaços e metacaracteres.

Execute `reproduce.sh calls` para conferir os mesmos IDs pelos dois
processos, com tamanho de página 1 no cliente. [Fonte completa](client.prg)

## Fluxo de valores no ciclo seguinte

O mesmo código-fonte também implementa as consultas reversa e direta do
Ciclo 8. [Comandos, snapshots e interpretação](../56-60-values/HARBOUR.md)

## Efeitos pelo mesmo cliente

Compile [client.prg](client.prg) e prepare o perfil fx conforme o [roteiro com seis exemplos](../61-65-effects/USAGE.md). A chamada abaixo usa o protocolo hbci.effects versão 1 e agrega páginas de duas linhas.

```bash
"$area/client" "$cli" "$project" "$state" fx effects Main 4 write "" 2
```

Para as outras perguntas troque Main e write por Change e argument, Shared e alias, Counter e escape, Scopes e external ou FlowUnknown e unknown. Confira os destinos e os limites das hipóteses antes de usar as respostas.

## Despacho, captura e efeito

Após a [preparação do Ciclo 10](../66-70-dispatch/USAGE.md), use o mesmo client.prg para pedir a sessão com cinco linhas por página.

```bash
"$area/client" "$cli" "$area/source" "$area/state" dispatch dispatch Result 1 "$pin" "" 5
"$area/client" "$cli" "$area/source" "$area/state" dispatch dispatch-details Result 1 "" "" 5
```

O primeiro dispatch é o perfil. O segundo argumento de direção escolhe a consulta compacta ou detalhada. Confira entry.scope.session e as linhas observed na primeira, spelling_fragments e implementation_steps na segunda. A string vazia depois do recibo pode receber o número histórico correspondente.

## Prévia integral

Após a [preparação de rtl11](../71-75-refactor/SETUP.md), execute
`"$area/client" "$cli" "$PWD" "$area/state" rtl11 rename src/rtl/alert.prg 28 37 cNormal`.
Repita com cColorHigh. Confira decision, rows e first_missing em hbci.rename v1.
[Resultados e limites](../71-75-refactor/USAGE.md).

## Auditoria opcional

Com [intl](../76-80-diagnostics/SETUP.md), execute
`"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg Len`.
A resposta integral hbci.audit v1 conserva gaps, ocorrência e alternativas. [Resultado e alcance](../76-80-diagnostics/USAGE.md).

## 80E · estado da interface

Com a [instalação privada de intl](../76-80-diagnostics/SETUP.md), rode
`"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg Len`.
Os cinco sítios permanecem no protocolo v1. A ABI 10 expõe authority.stack e outras lacunas. O cliente apenas transporta a grafia. Exemplos anteriores de propostas, fluxo, efeitos e candidatos de classe dependem do [modo histórico](../80a-80e-authority/REPORT.md). Leia sempre gaps e decision.
