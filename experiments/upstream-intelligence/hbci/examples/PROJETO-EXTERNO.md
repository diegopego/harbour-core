# Abra uma aplicação Harbour em cinco minutos

Execute em Bash a partir da raiz do checkout com o hbmk2 local e a
toolchain descrita no guia de instalação. A primeira instalação compila
o observador. Todos os arquivos criados pelo roteiro ficam num diretório
temporário removido ao sair do subshell.

```bash
(
set -euo pipefail
CORE=$PWD
TOOL="$CORE/experiments/upstream-intelligence/hbci"
AREA=$(mktemp -d /tmp/hbci-app.XXXXXXXX)
trap 'rm -rf -- "$AREA"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$AREA" TMP="$AREA" TEMP="$AREA"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0

python3 -B "$TOOL/install.py" install --prefix "$AREA/prefix" --compiler-source "$CORE"
APP="$AREA/app"
mkdir "$APP"
cp "$TOOL/examples/app/"* "$APP/"
HBCI=("$AREA/prefix/bin/hbci" --project "$APP" --state-dir "$AREA/state")
HBNF="$CORE/contrib/hbnf/hbnf.hbc"

"${HBCI[@]}" inventory
"${HBCI[@]}" --profile standard init --hbp standard.hbp \
  --hbmk2 "$CORE/bin/linux/gcc/hbmk2" --package "$HBNF"
"${HBCI[@]}" --profile standard index
"${HBCI[@]}" --profile audit init --hbp audit.hbp \
  --hbmk2 "$CORE/bin/linux/gcc/hbmk2" --package "$HBNF"
"${HBCI[@]}" --profile audit index

"${HBCI[@]}" --profile standard functions --name Combine
"${HBCI[@]}" --profile standard callers --name Combine
"${HBCI[@]}" --profile audit callers --name Audit
"${HBCI[@]}" --profile standard packages --name hbnf
"${HBCI[@]}" --profile standard uses --name ft_GCD
"${HBCI[@]}" --profile standard impact --unit app.ch

printf '#define APP_BONUS 2\n' > "$APP/app.ch"
"${HBCI[@]}" --profile standard status
"${HBCI[@]}" --profile standard update --details
"${HBCI[@]}" --profile standard functions --name Combine --snapshot 1
"${HBCI[@]}" doctor --integrity
)
```

O inventário encontra três PRGs, inclusive `orphan.PRG`. A receita
seleciona dois. `functions` localiza Combine em `worker.prg:1:10`.
`callers` aponta para `main.prg:4:21` e apresenta Combine como
declaração candidata no perfil. `packages` identifica o HBC hbnf
processado. A chamada externa a ft_GCD continua sem provedor comprovado.
Consulte a biblioteca no checkout com um perfil HBP próprio para abrir
sua definição.

Após editar `app.ch`, `status` informa `stale`. O update recolhe
`main.prg` e reaproveita `worker.prg`. Sem `--profile`, os dois
perfis tornam a seleção ambígua. No teste automático, editar só
`worker.prg` preserva a outra geração. Mudar `appopts.hbc` ou a lista
do HBP cria uma nova receita para o perfil. Renomear a unidade move
a localização da definição. Removê-la mantém a chamada externa sem
declaração no recorte. O snapshot 1 conserva a localização anterior.

Para repetir todo o controle, inclusive renomeação, remoção e edição
de configuração, use:

```bash
experiments/upstream-intelligence/21-25-projects/reproduce.sh 25
```
