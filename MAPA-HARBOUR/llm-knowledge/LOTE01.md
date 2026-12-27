# Lote 01 · relatório de investigação
Base harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53. Inventário reconciliado com 3.840 blobs e 299 pastas incluindo a raiz. A [lista nominal](manifest.jsonl) registra 66 inspeções dirigidas com descrição e autorrevisão, zero revisões independentes e 3.774 pendências externas. Há 17 índices físicos incluindo raiz e intermediários, 282 pastas sem índice. [Lacunas por pasta](_audit/cobertura.tsv).

| Bloco | Entradas | Descoberta e referência |
|---|---:|---|
| B001 | 10 | [hbmk2](utils/hbmk2/_details/hbmk2.prg/fluxo.md) agrupa PRGs e pode chamar o compilador internamente. Os [plugins](utils/hbmk2/examples/README.md) permitem introduzir novos produtores de C. |
| B002 | 19 | [Ajuda](utils/hbmk2/doc/README.md) gerada por HRB e HBL temporários. [Catálogos](utils/hbmk2/po/README.md) com 64 a 618 linhas msgid. Paridade desconhecida. |
| B003 | 6 | [Pré-processador](src/pp/README.md) separa tabela opcional da ponte e oferece saídas distintas de texto e traço. |
| B004 | 6 | [MEM:](contrib/hbmemio/README.md) permite reutilizar operações de banco sobre arquivos em memória. Bloqueio por faixa retorna sucesso sem implementação. |
| B005 | 25 | [Raiz](INDEX.md), [configuração](config/README.md) e [contrib](contrib/README.md). A consulta JSON sustenta ordenação de projetos sem garantir resolução final de dependências. |

## Revisão e continuidade
Priorizar revisão independente de traceonly com reconstrução, árvores com ciclos, concorrência e vida útil em memio.c, expansão de regras em ppcore.c e detecção de versões do Clang BSD. Não foram confirmados resultados de execução, equivalência das traduções ou funcionamento por plataforma. Para lotes futuros registrar primeiro a cadeia de includes de Make e os valores condicionais antes de atribuir comportamento a um compilador. [Amostra cega](_audit/calibration/tasks.md) e [primeira tentativa](_audit/calibration/primeira.md) separadas. Sem comparação de modelos ou custo aferido.

O caminho previsto ../harbour-core não existe. O banco em .. contém a revisão exata e também engloba o diretório do mapa. Após o levantamento, Diego autorizou commits locais exclusivos do mapa no branch compartilhado. Kit em 04e8ba2974. Sem publicação remota. [Progresso](PROGRESS.md) preserva a sequência. [Validação](VALIDATION.md) descreve os testes. B006 não iniciado.
