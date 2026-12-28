# Guia de adoção por projeto

## Vigente após 80E

Após preparar intl, use `hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name Len`.

[Preparação, três interfaces e limites](../80a-80e-authority/USAGE.md). A auditoria de Len mantém cinco sítios e cobertura parcial. Exemplos anteriores de rename, classes, fields, efeitos, fluxo e candidatos de despacho são históricos. Essas capacidades dependentes foram retiradas ou retornam lacunas. Permanecem mensagens observadas, sessões explícitas, vínculos e grafo de chamadas. Esta ressalva prevalece sobre o texto anterior abaixo.

Instale o HBCI em prefixo privado e defina uma base de estado fora do
projeto. Reutilize essa base entre processos. Uma investigação inicial
pode começar com duas unidades revisadas.

```bash
HBCI="$PREFIX/bin/hbci"
"$HBCI" version
"$HBCI" --state-dir "$STATE" --project "$CORE" --profile review \
  init --file contrib/hbnf/aavg.prg --file contrib/hbnf/asum.prg -I include
"$HBCI" --state-dir "$STATE" --project "$CORE" --profile review index --details
"$HBCI" --state-dir "$STATE" --project "$CORE" --profile review \
  uses --unit contrib/hbnf/aavg.prg --name ft_ASum
```

O resultado de ft_ASum aponta uma ocorrência e uma candidata pública
na biblioteca. Revise a receita de link quando a pergunta depender de
qual provedor foi selecionado. Para Core completo em Linux/GCC, use
`init --make core` com regras verificadas. Para aplicação própria, use
`init --file main.prg --file worker.prg -I include` ou um diretório
revisado. A captura de HBP é explícita e pressupõe revisão da receita.

Depois de editar, use `update --details` para ver o que foi recolhido
ou reutilizado. Use `status --details` para cobertura e recusas.
Consulte páginas sucessivas com `--offset` e `--expect-snapshot`.
Use `--snapshot` para examinar uma revisão histórica explicitamente.

```bash
"$HBCI" --state-dir "$STATE" --project "$APP" --profile default \
  impact --header include/report.ch
"$HBCI" --state-dir "$STATE" --project "$APP" --profile default \
  pp-calls --name NewReportValue
"$HBCI" --state-dir "$STATE" --project "$APP" doctor --integrity
```

Se um comando retornar `stale`, confira a raiz, o perfil e a versão e
atualize o índice. Se uma unidade foi recusada, consulte os detalhes
de indexação antes de ampliar a pesquisa. Para recuperar um banco
incompatível ou corrompido, use `rebuild --replace-index` somente quando
puder substituir a história daquele projeto. Para reversão e remoção,
siga os comandos do [guia de instalação](INSTALL.md).

## Clientes programáticos

A interface JSON da CLI pode servir como primeiro cliente de processos
Harbour. Um cliente nativo deve chamar o executável em processo separado,
preservar argv, status, stdout e stderr, validar campos obrigatórios e
carregar identidade de instalação, projeto, perfil e snapshot. O
primeiro recorte pode cobrir `version`, `status`, `functions` e
`uses`, com paginação. Um contrato versionado de respostas públicas
facilitaria a evolução desse cliente. SQLite permanece detalhe interno.
O cliente pode apresentar resultados ao Codex ou a interfaces Harbour
sem reproduzir gramática ou semântica da linguagem.

Para atribuir uma resposta antiga à ferramenta correta, anote o ID do
snapshot e consulte `explain --unit ARQUIVO --snapshot ID --details`.
A receita registrada inclui o binário observado com versão e hash. O
comando `version` descreve a instalação ativa e seu ABI, inclusive
quando o índice ainda contém snapshots produzidos por outra instalação.

## Proveniência de chamada

No perfil da unidade, use `path --at ARQUIVO LINHA COLUNA` e confira
`schema: hbci.path`, `version: 1`, `snapshot` e `rows[].id`. A coluna
é baseada nos bytes do fonte. Repita com `path --id ID` para abrir a
mesma ocorrência. Para listar as ocorrências de um símbolo, use
`path --name NOME --limit 1` e passe `next_offset` em `--offset` junto
com `--expect-snapshot` até a resposta devolver `null`.

Em uma chamada dentro de bloco, compare o offset de emissão, o offset
final no buffer da função e `pcode_final[].block.offset`. Uma
instrução removida pelo otimizador pode aparecer só na emissão.
Em um replay nativo, passe `--build ID --details` para ver produto C,
slot, regra PP, seleção do linker e origem C quando demonstrada.
`first_missing` indica o primeiro elo sem prova. As etapas seguintes
preservam os fatos disponíveis.

A tarefa reproduzível usa `ReservedLeaf` na linha 2 de
`reserved.prg`, com duas chamadas no mesmo bloco interno. Execute
`../46-50-provenance/reproduce.sh provenance` a partir deste diretório
para conferir coordenadas, IDs, paginação, perfil divergente e histórico
depois de editar a folha. Os processos de consulta usam a CLI instalada.

## Grafo de chamadas e impacto

Copie `main.prg`, `other.prg` e `graph.ch` das fixtures do Ciclo 7
para `$project` em uma área privada. Defina `hbci` como o executável
instalado e `state` como a raiz de estado externa.

```bash
h() { "$hbci" --project "$project" --state-dir "$state" --profile app "$@"; }
h init --mode 0 --file main.prg --file other.prg
h index
h call-graph --direction callees --name Walk --depth 5 --details
h call-graph --direction callers --name Common --depth 5 --details
h call-graph --direction impact --name Common --depth 5 --details
```

Use `functions --name LocalLeaf` para descobrir IDs das declarações
estáticas homônimas. Consulte `call-graph --direction callers --id ID`
com o ID escolhido. Abra `--details` para ver as ocorrências e as
evidências físicas, PP e da compilação. Passe `--build ID` quando
houver evidência explícita de link vinculada ao snapshot.

Depois de mover Common, rode `update` com a configuração revisada e
repita a consulta. Use `--snapshot ID` para examinar a resposta histórica.
Com paginação, envie `next_offset` em `--offset` e o snapshot original
em `--expect-snapshot`. Trate `truncated` e a paginação separadamente.
`schema` é `hbci.call-graph` e `version` é 1.

`direct` afirma associação da ocorrência e destino pelo compilador.
`candidate` e os estados externos registram possíveis destinos.
`build_selected` conserva a seleção observada no contexto solicitado.
`reference_only` registra tomada de referência. `unresolved_dynamic`
conserva seletor compilado com despacho em aberto. A direção `impact`
percorre as mesmas relações reversas de `callers` e expressa impacto
potencial. O [guia para Codex](AGENTS-HBCI.md) e o
[cliente Harbour](../51-55-calls/HARBOUR.md) cobrem as mesmas perguntas.

## Fluxo de valores

Em um perfil direto `app` que indexa `main.prg`, `middle.prg`,
`leaf.prg` e `controls.prg` das fixtures do Ciclo 8, use a CLI instalada
com os argumentos globais do projeto e perfil.

```bash
hbci --project "$project" --state-dir "$state" --profile app value-flow --name Main
hbci --project "$project" --state-dir "$state" --profile app value-flow \
  --name Main --value "$consumer_id" --direction backward --details
hbci --project "$project" --state-dir "$state" --profile app value-flow \
  --name Main --value "$b_id" --direction forward --details
hbci --project "$project" --state-dir "$state" --profile app value-flow \
  --name Main --value "$consumer_id" --direction backward --snapshot "$snapshot"
```

Obtenha `consumer_id` no nó `binary` de Main e `b_id` no nó `write`
de B. Reutilize filtros, direção, profundidade e orçamento nas páginas.
Passe `--expect-snapshot` com o snapshot da página inicial e
`--offset` com `next_offset`. A página padrão tem 25 linhas.
`truncated` indica limites da travessia e `gaps` mostra fronteiras da
construção. `--call-depth` controla quantas chamadas são abertas no
contexto. A consulta corrente exige `update` quando as fontes mudam.
A explicação de Branches, Binding e das fronteiras de provedor está no
[relatório](../56-60-values/REPORT.md). A mesma manutenção está disponível
pelo [cliente Harbour](../56-60-values/HARBOUR.md).

## Consultar efeitos

O perfil fx do [guia do Ciclo 9](../61-65-effects/USAGE.md) compara seis perguntas na CLI e no cliente Harbour. Use `hbci_fx effects --name Main --effect write --variable X` após a preparação do guia. Verifique path, targets, first_missing e gaps_observed. Uma página vazia não prova ausência. A opção --fresh ignora a cache de resumos e mantém as mesmas regras de atualidade.

## Seleção de método

No [exemplo instalado](../66-70-dispatch/USAGE.md), compare `hbci_demo dispatch --name Result --details` com `hbci_demo dispatch --name Result --evidence "$pin" --limit 100`. Confira candidatos, ocorrências, classe provedora, frame, corpo, caller_write e first_missing. O protocolo hbci.dispatch v1 usa paginação por snapshot. O recibo é explícito, restrito aos coordenadores experimentais e à geração de origem.

## Revisar uma renomeação

Com o [perfil rtl11](../71-75-refactor/SETUP.md), compare
`hbci_rtl rename --at src/rtl/alert.prg 28 37 --to cNormal` e
`hbci_rtl rename --at src/rtl/alert.prg 28 37 --to cColorHigh`.
A [prévia e a recusa](../71-75-refactor/USAGE.md) cobrem o parâmetro de Alert. Leia first_missing antes de considerar qualquer mudança.

## Auditoria externa por perfil

Com [intl](../76-80-diagnostics/SETUP.md), execute
`hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name Len`.
Confira site, occurrence, alternatives e gaps. [Exemplo, níveis e reversão](../76-80-diagnostics/USAGE.md).
