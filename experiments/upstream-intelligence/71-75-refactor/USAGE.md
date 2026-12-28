# Propostas em três interfaces

Use a [instalação temporária](SETUP.md). O exemplo trata do terceiro parâmetro formal com vínculo lexical local, sem mudar a posição dos argumentos.

## Codex

> No perfil rtl11, quais bytes de Alert mudariam ao chamar seu terceiro parâmetro de cNormal? Compare com cColorHigh. Explique o destino de cada ocorrência e a primeira lacuna. Preserve o código e não execute a aplicação.

## CLI

```bash
hbci_rtl rename --at src/rtl/alert.prg 28 37 --to cNormal
hbci_rtl rename --at src/rtl/alert.prg 28 37 --to cColorHigh
```

## Harbour

O [cliente compilável](../51-55-calls/client.prg) aceita arquivo, linha, coluna em bytes e destino após rename. Confere schema e versão, recusa continuação e devolve a resposta inteira.

```bash
"$area/client" "$cli" "$PWD" "$area/state" rtl11 rename src/rtl/alert.prg 28 37 cNormal
"$area/client" "$cli" "$PWD" "$area/state" rtl11 rename src/rtl/alert.prg 28 37 cColorHigh
```

## Leitura

Espere review com 11 intervalos em rows no primeiro caso e refused por colisão no segundo. O ID de declaration aparece em binding. Confira diff, files, recipe e first_missing. As colunas partem de 1. start inclui o primeiro byte e end aponta além do último, ambos com base zero. R e W são leitura e escrita. function_ref indica referência tomada. Não combine propostas de perfis ou snapshots diferentes. A CLI só mostra a prévia. Se o estado estiver stale, confira as mudanças e reindexe com hbci_rtl update. Os [custos medidos](REPORT.md) incluem novos processos.

O uso anterior informado por Diego foi independente com exposição a respostas. A verificação deste ciclo comparou CLI e cliente na mesma sessão que implementou a consulta. A descoberta independente permanece pendente. Registre em uma sessão futura a descoberta da interface, consultas, resposta e só depois a comparação com o gabarito separado.
