# Upstream 03 — Origem de tokens no PP

O experimento observa a cópia de um marcador regular no pré-processador
oficial do Harbour. Em seguida mede o que a ligação com o token de saída
e uma observação da leitura acrescentam ao caso PAIR.
[Relatório](REPORT.md) · [Especificação](SPEC.md)

Na raiz do checkout, com GCC, Python 3, patch e as bibliotecas compatíveis
locais em `lib/linux/gcc`, execute o comando abaixo.

```sh
experiments/upstream-intelligence/03-pp-trace/reproduce.sh
```

O programa escreve JSON no stdout. Os temporários ficam em uma área
privada e nova de `/tmp`, removida ao sair. A sonda exige `hbverbld.h`
gerado e `libhbpp.a`, `libhbnortl.a` e `libhbcommon.a`. Com
`bin/linux/gcc/harbour` e `bin/linux/gcc/hbmk2` disponíveis, o avaliador
inclui emissão de C e execução independente. A ausência desses binários
fica registrada e a comparação do PP pode ser executada separadamente.
[Proveniência](BASE.md)

| Modo | Evidência que acrescenta |
| --- | --- |
| `official` | Sonda pública de Upstream 02 com núcleo reconstruído do checkout. |
| `archive` | A mesma sonda usando o núcleo disponível na biblioteca local. |
| `copy` | Expansão, nome e índice do marcador, ocorrência, captura, IDs origem → cópia e encerramento da vida útil. |
| `output` | ID e sequência no retorno de `hb_pp_tokenGet`, mais invalidação quando um valor é reescrito. O ID zero indica vínculo não observado. |
| `physical` | Atribuição de arquivo e intervalo para identificadores físicos em linhas com prefixo preservado, seguida das mesmas relações de cópia e saída. |

Os patches são cumulativos e operam sobre um único fonte temporário por
etapa. A trilha é enviada a `UP03_EVENTS`. Os eventos são TSV, os nomes
de marcadores estão em hexadecimal e a sequência de saída coincide com
a da sonda pública no perfil medido. O cliente e o observador só recebem
os parâmetros normais de entrada e os destinos de saída. O avaliador,
em outro processo, compara a sequência de eventos com o gabarito e usa
o PP oficial para verificar mutações em offsets fixos.
[Gabarito](fixtures/gabarito.json) · [Resultados](results/observations.json)
