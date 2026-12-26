# Upstream 16 · Arquitetura e índice local

Requer Bash, Git e Python 3 com SQLite e funções JSON disponíveis.
Execute da raiz do checkout.

```sh
experiments/upstream-intelligence/16-architecture-index/reproduce.sh
```

O comando cria dois bancos em /tmp, abre cada um em outro processo,
executa a prova, compara a projeção com a publicada e verifica os bytes
do checkout, do índice Git e dos ignorados. O diretório privado é eliminado
ao sair. `--projection` imprime a projeção determinística.

Para interagir com o mesmo banco durante uma sessão temporária, da raiz:

```sh
(
  set -e
  lab=experiments/upstream-intelligence/16-architecture-index
  tmp16=$(mktemp -d /tmp/hb-up16.XXXXXXXX)
  trap 'rm -rf -- "$tmp16"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  export TMPDIR="$tmp16" PYTHONDONTWRITEBYTECODE=1
  q() { python3 -B "$lab/index.py" "$tmp16/index.sqlite" "$@"; }
  q import
  q uses src/rtl/alert.prg s_lNoAlert --series 11 --profile original
  q at src/rtl/alert.prg 25 --series 11 --profile sem-undoc
  q at src/rtl/dbedit.prg 97
  q at src/rtl/tgetlist.prg 206 --series 14
  q method src/rtl/tgetlist.prg Settle --series 14
  q bridge src/rtl/alert.prg HB_FUN_HB_GTALERT --build alert
  q bridge bridge.prg HB_FUN_BRIDGEPROBE
  q activate b
  q bridge bridge.prg HB_FUN_BRIDGEPROBE --build @active
  q evidence 15 /links/alert/selected/HB_FUN_HB_GTALERT
  q status
)
```

`at` aceita linha e coluna de bytes opcional, além de `--path` para
sítios em includes. A ordem física vem das coordenadas. O campo `order`
de envios corresponde à ordem nativa de emissão. `uses` consulta a inversa
da declaração dentre as coletas selecionadas. `bridge` retorna uma entrada
C com seus usos, candidatos e seleção contextual. `--build @active`
consulta o cenário persistido, e a omissão de `--build` mantém a
abstenção. `evidence` recupera o registro bruto via série e ponteiro
retornados pela consulta e verifica o hash da publicação.

O JSON compacto é o formato padrão. A vista padrão `historical` usa os
instantes publicados. `compatible` verifica as entradas conhecidas e
omite coletas desatualizadas. `current` exige prova de atualidade e
se abstém quando o manifesto é incompleto. Nenhuma das três vistas
recompila. `sample.json` seleciona unidades inteiras dos dados publicados,
com todos os perfis disponíveis para cada unidade selecionada. O catálogo
C abrange os builds e artefatos medidos em toda a publicação 15.

[Relatório](REPORT.md) · [Arquitetura](ARCHITECTURE.md) · [Contrato](CONTRACT.md)
· [Testes](test_index.py) · [Projeção](results/projection.json)
