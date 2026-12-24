# Upstream 02 — Origem de usos no pré-processador

[Relatório](REPORT.md) · [Base](BASE.md) · [Especificação](SPEC.md) ·
[Hipóteses](EXPERIMENTS.md) · [Resultados](results/README.md)

## Reprodução

No checkout que contém os dois SHAs de [BASE.md](BASE.md), execute:

```sh
lab=experiments/upstream-intelligence/02-pp-origin
"$lab/reproduce.sh" .upstream-02-replay
diff -ru "$lab/results/tokens" .upstream-02-replay/pp-origin-runs/results/tokens
```

O argumento é um diretório novo dentro do checkout. A reprodução usa
Bash, Git, Python 3, GCC e as dependências de build de
[Upstream 01](../01-tools/README.md). O build e as execuções ficam no
diretório descartável. Os resultados compactos são escritos em
`pp-origin-runs/results`. As saídas brutas, inclusive o C, ficam ao lado
da cópia de cada caso em `pp-origin-runs`. A comparação binária dos pares
usa os nomes originais em cada observação. Os hashes de C podem variar
entre versões do compilador C porque o Harbour registra essa versão.

## Cliente mínimo reutilizável

[probe.c](probe.c) liga os arquivos estáticos oficiais `libhbpp.a`,
`libhbnortl.a` e `libhbcommon.a`, além de `libm` e `librt`.
O cliente fornece `hb_verRevision` a partir do cabeçalho gerado, como
faz o executável Harbour. O comando de link e o uso são:

```sh
lab=$PWD/experiments/upstream-intelligence/02-pp-origin
control=$PWD/.upstream-02-replay
src=$control/source
gcc -std=c99 -Wall -Wextra -Werror -I"$src/include" "$lab/probe.c" \
  -L"$src/lib/linux/gcc" -lhbpp -lhbnortl -lhbcommon -lm -lrt -o "$control/probe"
cd "$control/pp-origin-runs/pair"
"$src/bin/linux/gcc/harbour" pair.prg "-i$src/include" -q0 -n -p -p+ -gc3
"$src/bin/linux/gcc/harbour" pair.prg "-i$src/include" -q0 -n -gd -gc3
"$control/probe" "$src/include" - pair.prg example.ppo example.ppt > example.tsv
cmp pair.ppo example.ppo
cmp pair.ppt example.ppt
cat pair.d pair.ppt
```

Para inspecionar a refutação após reproduzir, compare `pair` e
`pair-swapped` com `cmp`. Ambos têm o mesmo `pair.prg`, `pair.ppo`,
`pair.ppt`, `pair.d`, `pair.c` e `probe.tsv`. A regra editada está
em `pair.ch`. As execuções em
`mutation-pair-first`, `mutation-pair-first-swapped`,
`mutation-pair-second` e `mutation-pair-second-swapped`
mostram a ordem das chamadas em `./observe`.

A sonda aceita `-` para as regras embutidas ou um arquivo CH para
`-u`, um diretório de busca e nomes de defines sem valores. O modo
`probe --lex 'QOut( Tick() )'` usa o lexer de buffer oficial.
