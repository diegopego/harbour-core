# Upstream 15 — Consulta Harbour → C

Execute na raiz do checkout com o build Linux/GCC existente, GCC, Clang, binutils, Bison e Python. O reprodutor verifica duas rodadas vazias contra os resultados publicados. A opção `--record` regrava o conjunto após a conferência das rodadas e do inventário.

```sh
lab=experiments/upstream-intelligence/15-harbour-c
"$lab/reproduce.sh"
```

Cada comando devolve um objeto JSON. As posições usam linha e coluna em bytes, ambas a partir de 1. O parâmetro `--build` identifica a ligação observada, por exemplo `alert`, `a`, `b`, `ausente` e `adiada`.

```sh
python3 -B "$lab/hbc.py" use src/rtl/alert.prg --profile original --at 57 21 --build alert
python3 -B "$lab/hbc.py" use src/rtl/alert.prg --profile original --at 80 11 --build alert
python3 -B "$lab/hbc.py" use src/rtl/alert.prg --profile original --at 130 21 --build alert
python3 -B "$lab/hbc.py" use src/rtl/alert.prg --profile original --at 153 11 --build alert
python3 -B "$lab/hbc.py" inverse src/rtl/gtfunc.c --line 114 --build alert
```

O resultado direto inclui ocorrência, estágio gerado, ELF, candidatos e seleção. Sem `--build`, a seleção fica em abstenção. A consulta inversa conta separadamente declarações externas do C gerado, chamadas e referências Harbour ligadas à definição informada. `--revision` exige o identificador de revisão registrado para a unidade. A CLI também confere os arquivos atuais da unidade contra o registro e verifica o hash do conjunto publicado. Uma abstenção global retorna código 1. Uma abstenção numa etapa posterior preserva as etapas alcançadas.

[Relatório](REPORT.md) · [Base](BASE.md) · [Gabarito](EXPERIMENTS.md) · [Resultados resumidos](results/summary.json) · [Observações](results/observations.json.gz) · [Repetição](results/repeat.json)
