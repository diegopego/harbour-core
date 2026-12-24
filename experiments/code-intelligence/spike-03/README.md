# Spike 03 · Consultas semânticas e versões simuladas

Da raiz do checkout, em Linux x86-64 com GCC, Bison, Make, Python 3.10+,
`git`, `tar`, `rg`, `time` do GNU e as dependências usuais do build
do Harbour, execute:

```bash
kit=experiments/code-intelligence/spike-03
work=$(mktemp -d /tmp/harbour-spike03.XXXXXX)
JOBS=12 bash "$kit/reproduce.sh" "$work"
export HB_SPIKE03_WORK="$work"
python3 -B "$kit/replay.py" "$work"
python3 -B "$kit/query.py" --stdio
```

A reprodução extrai os fontes fixos do Git, prepara o controle, P1 e C,
executa as suítes e grava logs e resultados na área externa indicada.
O arquivo `results/session.jsonl` registra a sessão real com IDs e raiz
substituídos por marcadores. O replay reaplica as requisições na CLI,
substitui os marcadores por IDs retornados e compara o conteúdo das
respostas. A CLI começa em B. Passe `--variant C` para ver a sonda seletiva.
Os testes aceitam a mesma área preparada:

```bash
python3 -B "$kit/test_query.py" "$work"
python3 -B "$kit/test_query.py" "$work" --variant C
python3 -B "$kit/measure.py" "$work" --output "$work/rerun.json"
```

## Consulta e simulação pelo Bash

Os exemplos abaixo usam o PID e os descritores da mesma sessão em Bash.
Cada `send` escreve um JSON e lê uma linha. O offset da edição vem dos
bytes do arquivo. O erro simulado verifica a grafia esperada e a resposta
`expected_bytes` permite continuar na versão anterior.

```bash
coproc SPIKE03 { python3 -B "$kit/query.py" --stdio; }
send() {
  printf '%s\n' "$1" >&"${SPIKE03[1]}"
  IFS= read -r response <&"${SPIKE03[0]}"
  printf '%s\n' "$response"
}
snapshot() {
  python3 -c 'import json,sys; print(json.loads(sys.argv[1])["snapshot"])' "$response"
}

send '{"id":1,"op":"open","project":"cases/demo/demo.hbp","profile":"default"}'
s0=$(snapshot)
send "{\"id\":2,\"op\":\"resolve\",\"snapshot\":\"$s0\",\"file\":\"app.prg\",\"line\":23,\"byteColumn\":24}"
send "{\"id\":3,\"op\":\"references\",\"snapshot\":\"$s0\",\"file\":\"service.prg\",\"name\":\"Worker\",\"limit\":2}"

change() {
  python3 - "$kit" "$s0" "$1" "$2" <<'PY'
from pathlib import Path
import json
import sys
kit, snapshot, request_id, expected = sys.argv[1:]
raw = (Path(kit) / "cases/demo/app.prg").read_bytes()
start = raw.index(b"Worker", raw.index(b"TWICE"))
print(json.dumps(dict(id=int(request_id), op="update", snapshot=snapshot, changes=[
    dict(file="app.prg", start=start, end=start + len(b"Worker"), expected=expected, text="Spare")])))
PY
}
send "$(change 4 Nobody)"
send "$(change 5 Worker)"
s1=$(snapshot)
for current in "$s0" "$s1"; do
  send "{\"id\":6,\"op\":\"resolve\",\"snapshot\":\"$current\",\"file\":\"app.prg\",\"line\":8,\"byteColumn\":10}"
done
send "{\"id\":7,\"op\":\"diagnostics\",\"snapshot\":\"$s1\"}"
send "{\"id\":8,\"op\":\"release\",\"snapshot\":\"$s1\"}"
send "{\"id\":9,\"op\":\"release\",\"snapshot\":\"$s0\"}"
```

Para contrastar perfis, abra `cases/profile/variant.hbp` duas vezes na
mesma sessão com `default` e `own-worker` e consulte `profile.ch`
na linha 1, coluna 24. Para contrastar B com C, abra `cases/new/new.hbp`
e consulte `local.prg` nas linhas 12 e 13 sobre `Work`. Use
`rg -n 'JOINFN|JOINCALL' "$kit/cases/new/local.prg"` para localizar as
duas grafias. C associa uma delas ao símbolo estático e preserva os dois
contribuintes.

## Contrato e escopo

- `open` usa um HBP confiável com uma invocação Harbour reconhecida pelo
  `hbmk2 -traceonly -rebuild`. O caminho padrão é relativo à pasta do
  spike. Campo opcional `root` permite apontar para outro diretório
  local confiável. `own-worker` adiciona `-DOWN_WORKER` ao perfil HBP.
  O protótipo é local, serial e limitado a HBP autocontido em Linux/GCC.
  HBX explícito, links simbólicos e entradas fora da cópia ou dos headers
  preparados têm cobertura recusada.
- `resolve` recebe arquivo relativo ao HBP, linha e coluna em bytes,
  ambas a partir de 1. `source.start/end` e `update.changes.start/end`
  são offsets UTF-8 a partir de 0 e com fim exclusivo. CRLF é preservado.
  A grafia física é uma janela de bytes. Os papéis vêm do compilador.
- `references` aceita nome e arquivo da declaração ou posição da
  declaração. As âncoras retornadas podem ser usadas no campo
  `declaration`. Use `module` para distinguir declarações geradas da
  mesma posição de CH em módulos diferentes. `detail:true` inclui evidências e fragmentos.
  `nextCursor` é opaco e vale para aquela declaração naquele snapshot.
  `totalKnown` conta observações e `physicalIntervals` conta os
  intervalos simples distintos. `mayOverlapUnlocated` sinaliza quando
  uma observação sintática e uma emissão sem âncora podem ser do mesmo uso.
- `resolution:bound` aponta um alvo dentro do perfil observado.
  `candidate` indica uma possibilidade inferida. `emission:native-use`
  indica observação da geração de p-code. Ela não demonstra execução.
  `roleCoverage:no-role-evidence` pode indicar comentário, string, ramo
  inativo ou uma lacuna. `externalName` expõe a grafia pública para
  investigação de consumidores de runtime.
- `update` verifica intervalos, bytes esperados e sobreposições antes
  de materializar a cópia privada. Se o compilador rejeitar a edição,
  a resposta retorna um novo snapshot com `valid:false`. Consulte
  `diagnostics` desse snapshot e corrija-o ou derive diretamente do
  original. A versão inválida mostra fatos somente dos módulos com
  stream publicado. Use `release` para remover uma versão. O limite
  é oito versões por processo. O encerramento descarta as cópias
  privadas da sessão.
- IDs de nós, origens e slots pertencem à compilação de uma unidade.
  IDs de ocorrência e âncoras públicas pertencem ao snapshot. Os anchors
  antigos e os cursores de outras versões são rejeitados. `release`
  remove a versão solicitada e as demais permanecem consultáveis.

[Relatório](REPORT.md) · [Protocolo](EXPERIMENTS.md) · [Resultados](results/)
