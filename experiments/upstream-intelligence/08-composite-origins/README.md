# Reproduzir e consultar o Upstream 08

Na raiz do checkout, com o build Linux/GCC identificado em [BASE.md](BASE.md)
e Bison 3.8.2, use o reprodutor.

```bash
experiments/upstream-intelligence/08-composite-origins/reproduce.sh
```

A execução padrão confere as evidências publicadas após duas rodadas
em diretórios inicialmente vazios. `--minimum` reproduz só os quatro
perfis mínimos, incluindo as mutações, e imprime o gabarito conferido.
`--record` grava os três arquivos de resultados após o exame do
inventário e a comparação das duas rodadas.

A CLI usa os resultados publicados e retorna JSON em uma linha.
Os IDs são locais à unidade e ao perfil. As posições no PP e nos
arquivos sempre são intervalos em bytes `[início,fim)`. A consulta
inversa aceita intervalos sobrepostos e exige o SHA-256 exato do
arquivo. Cada entrada inclui os fragmentos correspondentes, suas
posições no valor PP e seus eventos encadeados.

```bash
python3 -B experiments/upstream-intelligence/08-composite-origins/composite.py src/rtl/tgetlist.prg original declaration 2
python3 -B experiments/upstream-intelligence/08-composite-origins/composite.py src/rtl/tgetlist.prg original inverse include/hbclass.ch 2a3ebed7d8a2664ec1715c646c0cdc02b82296d4fb355b6636b5a477c1aef968 5563 5564
python3 -B experiments/upstream-intelligence/08-composite-origins/composite.py option.prg raiz-opcao declaration 1
```

A primeira consulta retorna `HBGETLIST_READMODAL` com três fragmentos
em ordem. A segunda retorna 31 declarações e 31 contribuições.
A última retorna status 2, classificação parcial e os dois trechos
do valor PP. Preserva a coordenada de `A` e a razão da lacuna de
`Tail`. Uma resposta inversa com correspondências também traz o
número de declarações explícitas com lacunas. Quando há lacunas e
nenhum vínculo observado para o intervalo, a consulta retorna
`cobertura_fisica_parcial`. `zero_observado` vale no recorte
da unidade e do perfil.

[Relatório](REPORT.md) · [Observações](results/observations.json) · [Casos de tgetlist](results/tgetlist.tsv) · [Repetição](results/repeat.json)
