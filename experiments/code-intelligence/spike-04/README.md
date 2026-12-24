# Spike 04 · Evidência Harbour em sessões Codex

[Especificação](SPEC.md) · [Hipóteses](EXPERIMENTS.md) · [Relatório](REPORT.md)

## Preparar e repetir o piloto

Na raiz do checkout, em Linux x86-64 com GCC, Bison, Make, Python 3.10+,
`git`, `tar`, `rg` e GNU `time`:

```bash
kit=experiments/code-intelligence/spike-04
previous=experiments/code-intelligence/spike-03
work=$(mktemp -d /tmp/harbour-spike04.XXXXXX)
JOBS=12 bash "$previous/reproduce.sh" "$work"
python3 -B "$previous/review.py" "$work" "$work/regression"
python3 -B "$kit/pilot.py" "$work" "$work/pilot.json"
python3 -B "$kit/make_packages.py" "$work" "$work/packages"
python3 -B "$kit/validate.py" "$work/packages" > "$work/validation.json"
python3 -B "$kit/evaluate.py" --self-test
printf '%s\n' "$work/packages/A" "$work/packages/B"
```

`reproduce.sh` usa um build fixado e privado, incluindo as bibliotecas estáticas
e as sondas. Se já houver um build válido produzido pelo mesmo script,
aponte `work` para ele e gere os pacotes em um diretório novo. Os pacotes
carregam as ferramentas Harbour locais. Dependem do ambiente Linux/GCC
compatível para executar e linkar, além de Bash, `rg` e Python no braço B.

## Consultar pelo shell

Use um único comando Bash para uma sequência que compartilha snapshots.
O cliente usa B, o mesmo processamento de pedidos do Spike 03 e um diretório
privado para snapshots e produtos de compilação. O comando seguinte é executável
na raiz do checkout após a preparação.

```bash
coproc HB { python3 -B "$kit/consult.py" --work "$work"; }
send() {
  printf '%s\n' "$1" >&"${HB[1]}"
  IFS= read -r response <&"${HB[0]}"
  printf '%s\n' "$response"
}
field() {
  python3 -c 'import json,sys; print(json.loads(sys.argv[1])[sys.argv[2]])' "$response" "$1"
}
send '{"id":1,"op":"open","project":"cases/demo/demo.hbp"}'
s=$(field snapshot)
send "{\"id\":2,\"op\":\"resolve\",\"snapshot\":\"$s\",\"file\":\"app.prg\",\"line\":8,\"byteColumn\":10}"
h=$(field details)
send "{\"id\":3,\"op\":\"detail\",\"snapshot\":\"$s\",\"handle\":\"$h\"}"
send "{\"id\":4,\"op\":\"references\",\"snapshot\":\"$s\",\"file\":\"service.prg\",\"name\":\"Worker\"}"
send "{\"id\":5,\"op\":\"update\",\"snapshot\":\"$s\",\"changes\":[{\"file\":\"app.prg\",\"start\":186,\"end\":192,\"expected\":\"Worker\",\"text\":\"Spare\"}]}"
modified=$(field snapshot)
send "{\"id\":6,\"op\":\"diagnostics\",\"snapshot\":\"$modified\"}"
send "{\"id\":7,\"op\":\"release\",\"snapshot\":\"$modified\"}"
send "{\"id\":8,\"op\":\"release\",\"snapshot\":\"$s\"}"
```

Para HBP próprio, passe `root` apontando a pasta ou raiz confiável local e
`project` relativo a essa raiz. `resolve` usa arquivo, linha e coluna em
bytes a partir de 1. `references` aceita nome e arquivo da declaração ou a
posição da declaração. `update` usa offsets UTF-8 a partir de 0, fim exclusivo,
e devolve outra versão. Consulte o [contrato completo do Spike 03](../spike-03/README.md).

Passe `--format full` para receber o JSONL integral. No modo compacto,
o campo `details` pede a resposta daquele pedido via `detail` com o
snapshot indicado. Ela conserva cursores, âncoras e evidência. Comandos
em invocações distintas do shell abrem sessões distintas. Se precisar
continuar de outra invocação, repita as aberturas e simulações na ordem
anterior, recalcule IDs e cursores e conte os pedidos e seu tempo. Um
handle antigo expira quando a sessão termina, após `release` ou ao sair
da janela de 64 respostas recuperáveis.

## Duas sessões novas

1. Use `"$work/packages/A"` como diretório inicial da sessão A e
   `"$work/packages/B"` como diretório inicial da sessão B. Para isolar de fato,
   disponibilize a cada sessão somente sua cópia do pacote e os binários
   básicos do ambiente. Um diretório inicial sozinho permite subir e
   pesquisar o restante do sistema. Mantenha gabarito, avaliador e pacote
   oposto fora da área acessível de cada sessão.
2. Cole em cada sessão o conteúdo de seu `PROMPT.txt`, com **modo econômico**
   (duas tarefas por sessão, seção Econômico). Para o modo completo troque a primeira linha do prompt para
   **modo completo** (seis tarefas por sessão). Use o mesmo modelo, esforço,
   ferramentas básicas, tempo por tarefa e ambiente nas duas sessões.
3. Retire de cada pacote `answers.json`, `log.txt` e `environment.txt`.
   No checkout original execute:

```bash
python3 -B "$kit/evaluate.py" --arm A --mode economic --answers "$work/packages/A/answers.json"
python3 -B "$kit/evaluate.py" --arm B --mode economic --answers "$work/packages/B/answers.json"
```

Use `--mode full` para seis pares. Aplique [a rubrica](PROMPT-AVALIACAO.txt)
às justificativas e compare os resultados por par. Os arquivos [PROMPT-A.txt](PROMPT-A.txt)
e [PROMPT-B.txt](PROMPT-B.txt) também estão disponíveis no checkout. Os valores
de referência ficam em [GABARITO.json](GABARITO.json), fora dos pacotes.

As sessões independentes são coordenadas por Diego. Caso o caminho original
em `/tmp` tenha sido removido, gere os pacotes novamente pelos comandos acima.
