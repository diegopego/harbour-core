# Reproduzir e consultar

A partir da raiz do checkout, com o build local Linux/GCC descrito
em [BASE.md](BASE.md), execute:

```bash
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh
```

O script faz duas rodadas, compara os resultados integrais e confere
os JSONs publicados. O índice é materializado em /tmp durante a consulta
e removido ao sair. Os perfis consultáveis são `original`, `w2`,
`w3`, `threshold-w2`, `threshold-w3` e `missing-include`
(controle de falha). As consultas usam sequência do retorno do PP
ou chave física com caminho relativo, SHA-256 e intervalo em bytes
`[início,fim)`. A sequência conta os retornos de token a partir de 1.

```bash
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query direct original 7
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query inverse original src/rtl/tgetlist.prg af249d668369bcf0afaf05b8162337cff5f5fc62268e9ad971700cf08621d160 2652 2661
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query direct w3 6
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query inverse w3 include/hbclass.ch 2a3ebed7d8a2664ec1715c646c0cdc02b82296d4fb355b6636b5a477c1aef968 10215 10224
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query direct missing-include 1
experiments/upstream-intelligence/06-compiler-pp/reproduce.sh query direct ausente 1
```

Uma abstenção retorna status 2 e a razão em JSON. A referência B
é confrontada com o índice de C antes de responder. Uma origem física
indica uma relação entre bytes e retornos do PP na configuração
medida. As lacunas limitam a consulta inversa. O relatório documenta
os perfis, exemplos e a fronteira com o parser.
[Relatório](REPORT.md) · [Resultados](results/observations.json)
