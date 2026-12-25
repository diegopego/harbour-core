# Upstream 11

O spike observa o vínculo de STATICs e o consumo de uma referência
pelo compilador oficial do Harbour. Consulte o [relatório](REPORT.md),
o [gabarito físico](EXPERIMENTS.md) e os [dados](results/observations.json).

## Reproduzir no checkout

O script usa o build Linux/GCC existente e requer Git, Python 3,
GCC, GNU binutils, Bison e patch. Execute a partir da raiz.

```bash
lab=experiments/upstream-intelligence/11-static-bindings
"$lab/reproduce.sh"
```

Cada execução cria `/tmp/hb-up11.XXXXXXXX` com duas subáreas vazias,
aplica os patches a cópias individuais e compara o JSON com o resultado
publicado. O inventário confere HEAD, índice, checkout e ignorados.
A área temporária é removida também em erro, HUP, INT e TERM.
`--record` grava os dois JSON depois da comparação entre rodadas.

## Consultar

A declaração `S1` no perfil original de `alert.prg` retorna as
sequências de uso agrupadas em Alert, hb_Alert e __NoNoAlert.
A sequência 345 resolve a declaração local de `cMessage`.
Os dois perfis registram o mesmo arquivo físico com fluxos PP próprios.

```bash
lab=experiments/upstream-intelligence/11-static-bindings
unit=src/rtl/alert.prg
revision=c3db3f5bb204ca59f67bae114c7bff5e494975d3dc1a50ed001d10c6bcc37761
python3 -B "$lab/hbstatic.py" "$unit" original declaration S1
python3 -B "$lab/hbstatic.py" "$unit" sem-undoc declaration S1
python3 -B "$lab/hbstatic.py" "$unit" original use 345
python3 -B "$lab/hbstatic.py" "$unit" original line "$unit" "$revision" 113
python3 -B "$lab/hbstatic.py" "$unit" sem-undoc line "$unit" "$revision" 113
python3 -B "$lab/hbstatic.py" "$unit" original inverse "$unit" "$revision" 730 740
```

Cada resposta é JSON. Uma consulta insuficiente retorna código 2.
`reason` identifica uma lacuna de vínculo ou da consulta,
`access_gap` identifica a lacuna de acesso e `origin` descreve os
fragmentos físicos e lacunas de proveniência. Uma ausência genérica
de correspondência tem cobertura incompleta. A ausência de
`s_lNoAlert` no perfil `sem-undoc` foi conferida também no PP.
Os IDs valem dentro da unidade, perfil e variante publicados.
