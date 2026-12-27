# contrib/hbmemio/tests · Lote 01

Exercício de integração do driver com operações de banco e índice.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### hbmk.hbm

Parâmetros locais de teste. Inclui hbmemio.hbc e exige -w3 -es2. A carga automática depende do diretório e de lAutoHBM em hbmk2.prg (2472).

[Fonte · 1–3](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/tests/hbmk.hbm#L1-L3) · [contrib/hbmemio/hbmemio.hbc](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbc) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### test.prg

Exemplo com #require hbmemio e REQUEST HB_MEMIO. Abre mem:test, insere mil registros numéricos aleatórios, cria índice TAG f1, imprime com dbEval, fecha e solicita remoção por dbDrop. Sem asserção de ordem, persistência ou concorrência.

[Fonte · 1–19](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/tests/test.prg#L1-L19) · [contrib/hbmemio/memio.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/memio.c) · [contrib/hbmemio/tests/hbmk.hbm](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/tests/hbmk.hbm)
