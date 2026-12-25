# Upstream 12 — parâmetros e capturas de codeblocks

O [relatório](REPORT.md) apresenta as ligações nativas observadas em
`dbedit.prg:97` e os controles. [Especificação](SPEC.md) · [Gabarito](EXPERIMENTS.md) · [Base e build](BASE.md)

Do checkout com o build local compatível, execute o reprodutor. Ele
reconstrói B e C, compila os casos, executa as fixtures de controle
com A e compara duas rodadas com os dados versionados.

```bash
experiments/upstream-intelligence/12-codeblock-captures/reproduce.sh
```

O modo `--record` atualiza os dois JSONs após validar as duas rodadas.
Os dados compactos incluem status, hashes, coordenadas, IDs laterais
e elos nativos. [Observações](results/observations.json) · [Repetição](results/repeat.json)

A CLI emite um objeto JSON por chamada. Execute da raiz do checkout.

```bash
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original block-line 97
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original at 97 45
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original at 97 52
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original uses 20
```

`block 1` consulta o mesmo bloco de `dbedit.prg:97` pelo ID publicado.
`at` usa linha e coluna de byte a partir de 1. Use `at LINHA COLUNA
--file CAMINHO` para consultar outro arquivo daquele perfil.
`uses P1` consulta o parâmetro próprio. `uses 20` retorna usos dentro
e fora do bloco para o LOCAL de `dbEdit`. IDs valem somente dentro de
unidade, perfil e revisão. `--revision SHA` exige a revisão dos insumos
publicada no JSON. Sem a opção, a CLI consulta a revisão do próprio
artefato. `--data CAMINHO` permite indicar outro conjunto de dados.
Abstenções retornam `status: insuficiente` e status de processo 2.
