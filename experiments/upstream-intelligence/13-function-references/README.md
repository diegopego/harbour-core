# Upstream 13 — chamadas e referências a funções

O [relatório](REPORT.md) descreve a ligação de `Skipped` em
`dbedit.prg` e os controles. [Especificação](SPEC.md) · [Gabarito](EXPERIMENTS.md) · [Base e build](BASE.md)

Na raiz do checkout com o build local compatível, execute o reprodutor.

```bash
experiments/upstream-intelligence/13-function-references/reproduce.sh
```

O reprodutor compila cada perfil com A, B e C em duas rodadas,
compara os canais públicos e os fluxos herdados e confere o JSON
versionado. `--record` atualiza os resultados após validar as duas
rodadas. [Observações](results/observations.json) · [Repetição](results/repeat.json)

```bash
lab=experiments/upstream-intelligence/13-function-references
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original at 97 36
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original target 97 36
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original uses 4
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original function 1
python3 -B "$lab/hbref.py" src/rtl/dbedit.prg original block 1
python3 -B "$lab/hbref.py" direct.prg original target 2 25
python3 -B "$lab/hbref.py" direct.prg original uses 2
```

`at` consulta o uso. `target` acrescenta a declaração confirmada no
fim da compilação. `uses` retorna a inversa pelo ID de declaração.
`function` consulta o proprietário lexical e inclui seus usos em
blocos. `block` consulta o ID do bloco gerado. A resposta separa
`chamadas`, `referencias` e `demais`. Use `at LINHA COLUNA --file CAMINHO`
ou a mesma forma com `target` para consultar outro arquivo do perfil.
Linhas e colunas de byte começam em 1. Intervalos de byte começam em
0 e excluem o fim.

IDs, sequências e eventos são locais à unidade, ao perfil e à revisão.
`--revision SHA` exige a revisão dos arquivos publicada na resposta.
O valor padrão é a revisão do artefato, calculada a partir dos
arquivos abertos. As opções do compilador são identificadas pelo
perfil. `--data CAMINHO` substitui os dados publicados. Em caso de
unidade rejeitada ou dados insuficientes, a CLI emite um objeto com
`status: insuficiente` e retorna 2. Uma posição observada com
destino desconhecido conserva seu `state` no registro do uso.
