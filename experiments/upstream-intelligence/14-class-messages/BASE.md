# Base e ambiente

O checkout estava em `experiment/upstream-13-function-references`, SHA
`042631810c7109d83ed04ab15915422f43f01270`. O mesmo SHA foi conferido
com `git ls-remote origin` no fork `diegopego/harbour-core`. O índice
estava vazio e a alteração rastreada era o `SPIKE-MAIN.md` do operador.
A branch do Upstream 14 foi criada no checkout atual. O SHA-256 da
especificação e de sua cópia é
`38670c91e38937348e60585dfb41b24b4e3944fa7adb9638e35b18f85a63aeab`.

`src`, `include`, `config` e `Makefile` coincidem com
[Harbour Core 4b1fbdf964b8](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53).
Os PRGs reais são lidos do checkout. Os PRGs e cabeçalhos abertos nas
unidades reais são conferidos com os blobs desse commit. Os cabeçalhos
oficiais abertos pelas fixtures passam pela mesma conferência.

| Variante | Executável |
| --- | --- |
| A | `bin/linux/gcc/harbour`, Harbour 3.2.1dev r2612110204 |
| B | Variante C do Upstream 13, reconstruída por referência |
| C | B com a instrumentação temporária de mensagens e os elos adicionais do PP |

GCC 13.3.0, GNU ld 2.42, Bison 3.8.2 e Python 3.12.3 foram usados.
As flags da compilação original de A são desconhecidas. A ligação de
referência herdada recompõe A byte a byte. A compilação C usa
`-std=gnu99 -O2 -g0 -Wall -Wextra -Werror` e os mesmos includes de B,
acrescidos de `messages.h`. O parser é gerado com
`bison -d -o harboury.c harbour.y`. As tabelas e os códigos de tokens
B/C coincidem. A instrumentação conserva as produções oficiais do
Bison e usa suas localizações.

O mapa de ligação verifica o fornecedor único de cada símbolo
selecionado, a presença de `libhbcplr.a(ppcomp.o)` e a ausência dos
membros substituídos. São reutilizados o lexer instrumentado e as
bibliotecas `libhbcplr.a`, `libhbpp.a`, `libhbnortl.a` e
`libhbcommon.a`, com `-lm` e `-lrt`. A reconstrução temporária
inclui `expropta.c` para observar o ponto oficial em que o construtor
de `Eval` produz um envio. `exproptb.c` observa argumentos,
seleções e operações nos consumidores. `hbcomp.c` encerra as
identidades antes de liberar expressões. `ppcore.c` registra
dois elos adicionais em fluxo próprio. `hbmain.c` observa o símbolo
selecionado e o caminho do sublinhado de atribuição. O build e
os mapas brutos ficam na área privada. Os resultados contêm hashes,
fornecedores e flags.

Opções comuns por unidade são
`-q0 -n -p<output>/ -p+ -gc3 -o<output>/`. O perfil alternativo
acrescenta `-undef:HB_COMPAT_C53`. Os executáveis de controle foram
gerados por `hbmk2 -trace -gtstd`, com conferência do caminho de A.
Os PRGs reais foram compilados até C. As duas rodadas começam em
subdiretórios vazios de `mktemp -d /tmp/hb-up14.XXXXXXXX`. O trap
limpa a área em sucesso, erro e sinais. O inventário compara conteúdo
e modos dos arquivos visíveis e ignorados, status, branch, HEAD e
índice. A gravação explícita dos resultados ocorre após essa comparação.
