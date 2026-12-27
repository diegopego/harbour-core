# Guia de adoção por projeto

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
O cliente Harbour fica para a etapa 55.
