# Base e ambiente

| Referência | SHA |
| --- | --- |
| Base fixa do laboratório Upstream 01 | `12c0684feba5142c182af6540368af2497f549e2` |
| Master oficial anunciada por `git ls-remote` e base fixa do controle | `4b1fbdf964b8520ccd3a03d710512e50df682f53` |
| Ponta local anterior de `experiment/upstream-01-tools` | `08c0a8c93a092251bac1a972586565524650bbbd` |

O checkout atual recebeu `experiment/upstream-02-pp-origin` a partir da base
fixa do laboratório. A ponta local anterior guarda três documentos do
operador. As três remoções no índice coincidiam com a árvore da base
pedida. A troca de branch preservou a ausência dos documentos no diretório
e a adição local de `SPIKE-MAIN.md` no índice. `SPEC.md` é uma cópia integral
verificada por `cmp`.

O build exporta o commit oficial no checkout, com `git archive`. O script
do Upstream 01 verifica o hash Git de 1.600 blobs em `src`, `include`,
`config`, `utils` e `tests`. A reprodução repete a verificação depois
do build e dos testes. Os BAT têm CRLF no export conforme `.gitattributes`
e são normalizados para o hash. Foi usado Linux x86-64, GCC 13.3.0, GNU Make
4.3, com `HB_PLATFORM=linux HB_COMPILER=gcc HB_BUILD_CONTRIBS=no
HB_BUILD_DYN=no HB_BUILD_VERBOSE=yes` e oito jobs. O binário oficial
reporta Harbour 3.2.1dev (r2612232314).

Configuração declarada pelo operador para a sessão: GPT-6.2 Sol, esforço
Medium, velocidade Standard. A execução usou uma sessão, sem subagentes.

[Árvore oficial fixada](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53)
· [Verificação](results/verification.json)
