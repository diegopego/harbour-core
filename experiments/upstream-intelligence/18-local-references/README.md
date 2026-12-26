# Upstream 18 · Consultas de LOCAL e parâmetros

O observador opcional do Harbour estende a compilação e o índice do
Upstream 17. A saída JSON identifica a declaração e os usos comprovados
na geração consultada e informa cobertura parcial, inclusive com zero
referências observadas.

## Reproduzir

Na raiz deste checkout, com Linux, Bash, Git, GCC, GNU ld, Bison,
GNU patch e Python 3.10+ com SQLite:

```bash
experiments/upstream-intelligence/18-local-references/reproduce.sh
experiments/upstream-intelligence/18-local-references/reproduce.sh --evidence
experiments/upstream-intelligence/18-local-references/reproduce.sh --projection
```

O reprodutor cria duas áreas `/tmp/hb-up18.XXXXXXXX`, executa toda a
aceitação, compara a projeção lógica e confere o inventário de arquivos
versionados, não versionados, ignorados e o índice Git. A limpeza é
automática em saída, erro ou sinal. `$ROOT` e `$AREA` nos resultados
representam o checkout e a área da rodada.

A base do laboratório é o commit `13419d33652dae8986913f7ae25417697c13a536`.
`up18.py` valida os arquivos do 17 contra esse commit e materializa
somente os arquivos nomeados em `runtime.patch`. O build reutiliza o
patch do 17 e aplica `compiler.patch` a esses mesmos fontes do compilador
em uma sobreposição de arquivos individuais. O restante é lido no
checkout. O build valida os fontes e headers oficiais contra
`4b1fbdf964b8520ccd3a03d710512e50df682f53` e compara as tabelas
e os códigos de token gerados pelo Bison. `patch --fuzz=0` aplica os deltas
sobre a base conferida. O script usa as fixtures operacionais do 17 por
referência e materializa apenas as que os testes editam.

## Sessão de consulta e edição

Execute da raiz. Cada chamada a `hb18` inicia outro processo.

```bash
(
  set -euo pipefail
  area=$(mktemp -d /tmp/hb-up18.XXXXXXXX)
  trap 'status=$?; trap - EXIT; rm -rf -- "$area"; exit "$status"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
  lab="$PWD/experiments/upstream-intelligence/18-local-references"
  hb18() { python3 -B "$lab/up18.py" "$area" "$@"; }
  field() { python3 -B -c 'import json,sys; print(json.load(sys.stdin)[sys.argv[1]])' "$1"; }
  identity() { python3 -B -c 'import json,sys; print(json.load(sys.stdin)["declaration"]["identity"])'; }

  hb18 prepare
  real="$PWD/src/rtl/dirscan.prg"
  hb18 index "$real" -I "$PWD/include" --mode 0
  hb18 at "$real" 90 7
  hb18 at "$real" 90 30
  id=$(hb18 at "$real" 90 30 | identity)
  hb18 refs "$real" "$id"

  reserved="$PWD/src/rtl/wait.prg"
  hb18 index "$reserved" -I "$PWD/include"
  hb18 at "$reserved" 77 11
  hb18 refs "$reserved" "$(hb18 at "$reserved" 77 11 | identity)"

  edit="$area/identity.prg"
  cp "$lab/fixtures/identity.prg" "$edit"
  old=$(hb18 index "$edit" | field generation)
  id=$(hb18 at "$edit" 9 17 | identity)
  hb18 refs "$edit" "$id"
  python3 -B - "$edit" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
original = path.read_text()
path.write_text("// edição controlada\n\n" + original.replace(
    "   RETURN x + spare", "   spare := x\n   RETURN x + spare"))
PY
  hb18 verify "$edit"
  hb18 at "$edit" 9 10
  hb18 update "$edit"
  hb18 at "$edit" 12 13
  hb18 refs "$edit" "$id"
  hb18 refs "$edit" "$id" --history "$old"

  limits="$lab/fixtures/limits.prg"
  hb18 index "$limits"
  hb18 at "$limits" 5 4
  hb18 at "$limits" 6 4 --details
  hb18 at "$limits" 7 23
)
```

`collect PRG` reserva e coleta um ticket. `import TICKET` valida e promove.
`index PRG` executa os dois passos. Use `-I`, `-D` e `--mode 0|3` para
configurar uma receita suportada. `at PRG LINHA COLUNA --file ARQUIVO`
consulta uma posição em arquivo incluído. `verify`, `at` e `refs`
aceitam `--profile`, `--history` e `--details`. `update` aceita o
seletor de perfil. As coordenadas usam bytes base 1.

[Contrato](CONTRACT.md) · [Relatório](REPORT.md) · [Gabaritos](GABARITOS.md)
· [Testes](test_local.py) · [Especificação](SPEC.md)
