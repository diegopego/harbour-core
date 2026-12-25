# Reproduzir e consultar o Upstream 07

Na raiz do checkout, com o build local Linux/GCC identificado em
[BASE.md](BASE.md) e Bison 3.8.2, rode:

```bash
experiments/upstream-intelligence/07-declarations/reproduce.sh
```

O script reproduz duas vezes, compara os JSON publicados e confere
o inventário do checkout. Os PRGs reais são lidos no checkout e
compilados até C. O processo usa e limpa uma área temporária própria.
`--record` atualiza apenas os dois JSON do spike após a auditoria
do inventário.

A CLI usa o JSON publicado e dispensa compilação. Use Python 3
para obter JSON em uma linha:

```bash
python3 -B experiments/upstream-intelligence/07-declarations/declarations.py src/rtl/alert.prg original list
python3 -B experiments/upstream-intelligence/07-declarations/declarations.py src/rtl/alert.prg original name hb_Alert
python3 -B experiments/upstream-intelligence/07-declarations/declarations.py src/rtl/alert.prg original origin 3
python3 -B experiments/upstream-intelligence/07-declarations/declarations.py src/rtl/alert.prg original inverse src/rtl/alert.prg c3db3f5bb204ca59f67bae114c7bff5e494975d3dc1a50ed001d10c6bcc37761 4171 4182
python3 -B experiments/upstream-intelligence/07-declarations/declarations.py src/rtl/alert.prg sem-clp-undoc name __NoNoAlert
```

| Comando | Resultado conferido |
| --- | --- |
| `list` | `ALERT` (1), `HB_ALERT` (2), `__NONOALERT` (3), `(_INITSTATICS00001)` (4, sintético) |
| `name hb_Alert` | ID 2, sequência 257, bytes `[2269,2277)` |
| `origin 3` | `__NoNoAlert`, sequência 606, bytes `[4171,4182)` |
| `inverse … 4171 4182` | ID 3 |
| `sem-clp-undoc name __NoNoAlert` | `zero_observado` |

Os IDs valem para a execução observada da unidade e perfil indicados.
Cada resposta inclui a configuração e a revisão do conjunto de
arquivos. A inversa usa o SHA-256 do arquivo e o intervalo exato,
medido em bytes. Os caminhos reais são relativos à raiz do checkout.
Os caminhos de fixtures são relativos ao diretório das fixtures ou ao
diretório temporário do perfil que as editou.

A enumeração retorna os registros aceitos em uma unidade válida,
incluindo sintéticos, e mantém registros com origem ausente.
`origin` retorna status 2 com o registro e a razão quando falta
prova física. Perfil ausente, nome ambíguo, revisão errada,
dados incompletos e falha de compilação também retornam status 2
com razão em JSON. Uma inversa sem correspondência pode retornar
`cobertura_fisica_parcial` se houver declarações explícitas sem
origem demonstrada. `zero_observado` descreve somente a unidade e
o perfil consultados. `--data` seleciona outro JSON da mesma
estrutura.

[Relatório](REPORT.md) · [Observações e provas](results/observations.json) · [Repetição](results/repeat.json)
