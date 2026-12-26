# Base e proveniência do build

O ponto de partida foi `2a374166587b541734d9a643008d72d4530a18f1` de `experiment/upstream-14-class-messages`, confirmado com `git ls-remote` em `https://github.com/diegopego/harbour-core.git`. O índice estava vazio. A edição local de `SPIKE-MAIN.md` foi preservada byte a byte em `SPEC.md`. SHA-256 da especificação `eb3e91b86a97cc972640d0ba80ff6a43bab6b39e509cd222ba9d3eb3cf17957d`.

Os fontes de `src`, `include`, `config` e o `Makefile` coincidem com o Core `4b1fbdf964b8520ccd3a03d710512e50df682f53`. A coleta compara os blobs relevantes do Core com o checkout e identifica por SHA-256 os PRGs, os CH abertos, os headers registrados por GCC, os objetos e os archives. `hbverbld.h`, quando encontrado como dependência, é um produto local do build. Os hashes de bibliotecas e objetos identificam bytes observados e têm validade independente da revisão dos fontes.

| Variante | Entrada e finalidade |
| --- | --- |
| A | `bin/linux/gcc/harbour` intacto, Harbour 3.2.1dev r2612110204 |
| B | Observador do 13, reconstruído por referência |
| C | Observador do 14 para chamadas, proveniência e mensagens, reconstruído por referência |
| ELF experimental | C de A e wrappers C do checkout compilados individualmente com GCC |
| Ligação experimental | Driver mínimo, objetos explícitos, archives experimentais e bibliotecas existentes |

GCC 13.3.0, Clang 18.1.3, GNU binutils 2.42, Bison 3.8.2 e Python 3.12.3 em Linux x86-64. O C de A e os wrappers usam `-O3 -W -Wall -pipe -I<checkout>/include -g3` e `-ffile-prefix-map` para o checkout e a rodada. As opções de aviso e otimização conferem com `config/linux/gcc.mk` e o padrão observado em `hbmk2 -trace -gtstd`. As flags históricas do build existente são desconhecidas. O reprodutor registra o objeto com DWARF e a identidade da cópia com `objcopy --strip-debug`, além da presença de DWARF nos membros preexistentes. O Clang lê as mesmas unidades com as opções comuns e entrega a AST nativa em JSON. GCC e o DWARF do próprio objeto corroboram as expansões e as linhas. Os offsets de ponteiros na tabela vêm de `sizeof(HB_SYMB)` e `offsetof(HB_SYMB, value.pFunPtr)`, avaliados pelo C e medidos pela tabela ELF.

As opções Harbour comuns são `-q0 -n -p<saída>/ -p+ -gc3 -o<saída>/`, com `-iinclude` para as unidades reais. Os casos de regressão usam o mesmo fluxo, com o rótulo local `regressao`. A implementação e os testes reaproveitam os coletores e os elos de ligação de 06–09 e 11–14, o inventário de 10, a identidade de chamada de 13 e os controles de registro e envio de 14. `collect14.build` compila cópias isoladas das unidades indispensáveis aos patches anteriores em `/tmp`. Os reprodutores que exportam a árvore ficam fora do fluxo. As tabelas Bison e os códigos nativos de tokens são conferidos pelo build herdado. O Upstream 15 usa o observador existente sem instrumentação adicional.

A ligação GNU usa a ordem Linux/GCC observada com `hbmk2 -trace -gtstd` em driver temporário e o grupo de bibliotecas do Core. Os objetos Harbour e os archives experimentais precedem o grupo. Cada ligação arquiva a linha de comando em forma normalizada, a ordem, os hashes, a projeção do rastreio e do mapa, a definição final e os membros relevantes. Os caminhos de máquina indicados por `<checkout>` e `<rodada>` são substituições apenas para registrar comandos e metadados. Os mapas, executáveis e logs brutos são descartados com a área privada, inclusive em erro ou sinal. O inventário compara arquivos, ignorados, status e índice antes e depois das duas rodadas.
