# Base e proveniência

A branch `experiment/upstream-06-compiler-pp` parte de
`21c05c517561e72f195051dec68ed88c8f2a41dd`, confirmado com
`git ls-remote` no fork de Diego. O checkout inicial estava na
branch de 05, com a especificação nova já versionada localmente
em `472cf611a3` e índice limpo. A única diferença dessa ponta local
em relação à base publicada era `SPIKE-MAIN.md`. A nova branch
conservou esses bytes em commit separado. `SPEC.md` coincide
byte a byte, com SHA-256
`bd780d6818ddcc9d96261f6e75d128ab64019356cff74984cb51ddb203a8ec6a`.
[Base publicada](https://github.com/diegopego/harbour-core/tree/21c05c517561e72f195051dec68ed88c8f2a41dd)

Os fontes rastreados em `src`, `include` e `config` coincidiram
com Harbour Core `4b1fbdf964b8520ccd3a03d710512e50df682f53`.
O blob de `ppcore.c` é `5b1f289969edac54abda5c79405cea4c806b25e7`.
Cada PRG/CH aberto no caso real teve também os bytes conferidos
contra o blob correspondente. O binário local declara Harbour
3.2.1dev `r2612110204`. Essa revisão declarada antecede a dos fontes
do checkout. Entre o commit local do horário declarado
(`c3ab0b9d45`) e o controle, as diferenças nos diretórios de PP,
compilador, main, common, includes e configuração aparecem em
`include/hbapifs.h`, `src/common/hbstr.c` e
`src/common/hbstrbm.c`. As flags originais completas do build
são desconhecidas. A comparação demonstrada vale para o binário
local identificado por hash, com os fontes oficiais indicados.
[Controle oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Insumos e hashes](results/observations.json)

GCC 13.3.0, GNU ld 2.42 e Python 3.12.3 foram usados. O relink
com `src/main/obj/linux/gcc/harbour.o` e as bibliotecas estáticas em
`lib/linux/gcc` (`hbcplr`, `hbpp`, `hbnortl`, `hbcommon`, seguidas
de `-lm -lrt`) recriou A byte a byte. Conferimos que `ppcore.o`,
`pptable.o`, `ppcomp.o`, `complex.o` e `harboury.o` dos arquivos
estáticos coincidem com os objetos do build local. Em B/C, `B.o`
ou `C.o` entra antes das bibliotecas e o membro original
`libhbpp.a(ppcore.o)` fica fora da ligação. O mapa, o rastreio
de símbolos do linker e `nm` confirmaram um provedor de
`hb_pp_tokenGet`, `hb_compInitPP` de `ppcomp.o` e
`hb_pp_CompilerSwitch` local ao executável. B/C foram compilados
com `-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`, conferindo o tipo
21 com o cabeçalho oficial. C acrescenta os defines de instrumentação
e os patches de 03–05 com fuzz zero, sobre a única cópia temporária
de fonte, `ppcore.c`. [Ligação e verificação](measure.py)

A execução usa ambiente controlado, com locale C e TZ UTC. Para o
caso real o diretório lógico é a raiz, com `-iinclude`, regras
embutidas, arquitetura e defines dinâmicos oficiais, sem defines
adicionais nem arquivos de regras extras. Os controles usam PRGs
criados na área temporária. A/B/C usam
`-q0 -n -p<output>/ -p+ -gc3 -o<output>/`, com os mesmos nomes e
diretório de saída na tríade. Cada resultado é movido para sua
pasta de captura antes da próxima execução.
[Previsões registradas antes da coleta](EXPERIMENTS.md)

O reprodutor usa duas áreas vazias dentro de
`/tmp/hb-up06.XXXXXXXX`, desativa bytecode Python e direciona
saídas, caches, objetos e mapas para essa pasta. O trap limpa
somente essa pasta, inclusive em erro e nos sinais HUP, INT e
TERM. A guarda de 04 inventaria conteúdo dos arquivos rastreados
e locais, índice, status, HEAD e hashes de 869 arquivos ignorados
antes e depois. Os artefatos publicados foram escritos na pasta
do spike após a conferência. [Manifesto](results/repeat.json)

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
