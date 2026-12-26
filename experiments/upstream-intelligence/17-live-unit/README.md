# Upstream 17 · Consulta de PRG vivo

O protótipo compila um PRG com o Harbour oficial instrumentado, registra
vínculos nativos de parâmetros formais e promove uma geração em SQLite.
A consulta verifica os arquivos abertos e as tentativas de abertura
malsucedidas do PP. Uma geração explícita pode ser consultada como histórica.

## Reproduzir a aceitação

No checkout que contém este spike, em Linux x86-64 com Bash, Git, GCC,
GNU ld, Bison, GNU patch e Python 3 com SQLite:

```sh
experiments/upstream-intelligence/17-live-unit/reproduce.sh
experiments/upstream-intelligence/17-live-unit/reproduce.sh --evidence
```

O script compila o observador e a referência em duas áreas limpas,
executa a bateria, compara a projeção e confere os bytes do checkout,
do staging e dos arquivos ignorados. O modo `--evidence` também imprime
receitas, diagnósticos, produtos, contagens e medições. Os caminhos
`$ROOT` e `$AREA` nos resultados representam o checkout e a área da rodada.

## Sessão copiável

Execute da raiz. Cada chamada de `hb17` inicia um processo novo.
A edição ocorre na cópia da fixture na área temporária.

```bash
(
  set -euo pipefail
  area=$(mktemp -d /tmp/hb-up17.XXXXXXXX)
  trap 'status=$?; trap - EXIT; rm -rf -- "$area"; exit "$status"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  export TMPDIR="$area" TMP="$area" TEMP="$area" XDG_CACHE_HOME="$area/cache"
  export PYTHONDONTWRITEBYTECODE=1
  lab="$PWD/experiments/upstream-intelligence/17-live-unit"
  hb17() { python3 -B "$lab/live.py" "$area" "$@"; }

  hb17 prepare
  real="$PWD/src/rtl/dirscan.prg"
  hb17 index "$real" -I "$PWD/include"
  hb17 at "$real" 76 53
  identity=$(hb17 at "$real" 76 53 | python3 -B -c 'import json,sys; print(json.load(sys.stdin)["declaration"]["identity"])')
  hb17 refs "$real" "$identity"

  source="$area/edit.prg"
  mkdir "$area/first" "$area/second"
  cp "$lab/fixtures/edit.prg" "$source"
  cp "$lab/fixtures/second/branch.ch" "$area/second/branch.ch"
  old=$(hb17 index "$source" -I "$area/first" -I "$area/second" |
    python3 -B -c 'import json,sys; print(json.load(sys.stdin)["generation"])')
  hb17 at "$source" 10 11

  python3 -B - "$source" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
p.write_text("// edição controlada\n\n" + p.read_text().replace(
    "   RETURN xValue", "   xValue := CloneValue( xValue )\n   RETURN xValue", 1))
PY

  hb17 verify "$source"
  hb17 at "$source" 10 11
  hb17 update "$source"
  hb17 at "$source" 13 11
  hb17 at "$source" 10 11 --history "$old"
)
```

| Comando | Uso |
| --- | --- |
| `prepare` | Constrói a referência oficial e o compilador instrumentado. |
| `collect PRG [-I DIR] [-D DEFINE] [--mode 0\|3]` | Coleta e retorna um ticket. Guarda fluxo, diagnósticos e saídas em `runs/TICKET/`. |
| `import TICKET` | Valida e publica a execução já coletada. `index PRG` combina os dois passos. |
| `at PRG LINHA COLUNA [--file ARQUIVO]` | Usa a posição em bytes, base 1. Retorna declaração, proprietário, identidade e referências observadas. |
| `refs PRG IDENTIDADE` | Faz a inversa com a identidade retornada por `at`. |
| `verify PRG` | Verifica a geração ativa e as entradas. |
| `update PRG` | Repete a receita ativa e publica uma geração nova. |
| `--profile PERFIL` | Seleciona o perfil pelo valor retornado na publicação ou na resposta ambígua. |
| `--history GERAÇÃO` | Lê explicitamente a geração histórica com `at`, `refs` ou `verify`. |
| `--details` | Inclui receita, tentativas de abertura, revisões e tempos da consulta. |

[Relatório](REPORT.md) · [Contrato](CONTRACT.md) · [Testes](test_live.py)
· [Projeção](results/projection.json) · [Medições](results/evidence.json)
