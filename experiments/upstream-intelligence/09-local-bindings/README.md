# Reproduzir e consultar o Upstream 09

Na raiz do checkout, com o build local Linux/GCC e o Bison descritos
em [BASE.md](BASE.md), execute o reprodutor.

```bash
experiments/upstream-intelligence/09-local-bindings/reproduce.sh
```

O script repete o experimento em dois diretórios vazios, confirma
o inventário do checkout e compara os JSONs publicados. A opção
`--record` atualiza os dois JSONs após a comparação das duas rodadas
e do inventário.

A CLI lê os resultados publicados e emite JSON em uma linha.
O ID da função é o registro nativo de 07. Os IDs de declaração,
expressão e evento têm validade por unidade e perfil. A sequência
é a posição do retorno do PP. A consulta inversa usa caminho
relativo, SHA-256 do arquivo e sobreposição do intervalo em bytes
`[início,fim)`.

```bash
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original functions
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original declarations 1
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original declarations 2
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original use 76
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original uses 12
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py double.prg original inverse double.prg f2004cce2c04a267e70fbb588dc9e50d8b41811b932ed2cb09de71cb0ce564a6 87 88
```

A sequência 76 seleciona a declaração 1, o parâmetro de `Alert`.
A lista da declaração 12, o `LOCAL` de `hb_Alert`, inclui a
sequência 345, com vínculo comprovado e acesso indeterminado.
A inversa da fixture retorna duas ocorrências com sequências 11 e
13. Cada uma tem o fragmento físico correspondente e sua própria
identidade PP. A revisão dos arquivos abertos aparece em `files`.
`--data` seleciona outro JSON do mesmo formato.

Uma abstenção retorna código 2, com razão e evidência disponível.
A CLI diferencia perfil ausente, revisão errada, arquivo fora
do perfil, dados alterados, unidade sem conclusão positiva e
sequência sem uso observado. Uma inversa sem correspondência
informa cobertura incompleta. Em `tgetlist.prg`, somente o
registro de funções é consultável. Um vínculo confirmado pode
ter proveniência parcial ou papel de acesso indeterminado.

[Relatório](REPORT.md) · [Gabarito](EXPERIMENTS.md) · [Observações](results/observations.json)
