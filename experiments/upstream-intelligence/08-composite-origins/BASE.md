# Base e ambiente

A branch parte do Upstream 07 publicado em
`6ab1b1dfc7f9c34d3e21b615d4435bbffac951dd`.
A ponta local anterior `376fe37adb` difere em `SPIKE-MAIN.md`.
O índice e os arquivos locais estavam limpos. A ponta local e a ref
publicada de 07 foram preservadas. O conteúdo da especificação foi
recuperado dessa ponta local e registrado em commit separado
`ac8b580e80`. A cópia em `SPEC.md` é idêntica byte a byte, SHA-256
`5fedfed50dd2439e0954fb65e0d79baa22892d42fbcf71636a119790ff075d59`.
[Upstream 07 publicado](https://github.com/diegopego/harbour-core/tree/6ab1b1dfc7f9c34d3e21b615d4435bbffac951dd) · [Especificação](SPEC.md)

O remoto Harbour Core confirmou `4b1fbdf964b8520ccd3a03d710512e50df682f53`.
`src`, `include`, `config` e o `Makefile` coincidem com a revisão.
O coletor de 07 também confere cada PRG e CH real aberto contra o blob
oficial. A usa o Harbour Linux/GCC do checkout, 3.2.1dev `r2612110204`,
SHA-256 `fe46562251289a5a7585f39489b10b7b1676fb21396133c86512fa6471fd2ca0`.
A ligação de referência reproduziu A byte a byte. O build local
precede a revisão dos fontes e suas flags originais completas são
desconhecidas. [Core oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Base do 07](../07-declarations/BASE.md)

| Variante do 08 | Ligação |
| --- | --- |
| A | Binário intacto do checkout |
| B | C do Upstream 07, recompilado pelo `build.py` publicado |
| C | Mesmos objetos de B, com `ppcore.o` compilado com `join.patch` |
| Controles herdados | B de 07 para retorno do PP e D de 07 para o parser regenerado sem observação |

O novo objeto foi compilado com GCC 13.3.0 e as flags
`-std=gnu99 -O2 -g0 -Wall -Wextra -Werror -DUP03_OUTPUT -DUP03_PHYSICAL`.
Bison 3.8.2, GNU ld 2.42 e Python 3.12.3 foram usados. A construção
de 07 compara tabelas do parser, códigos de token e membros de arquivo
estático. A ligação de C verificou os cinco provedores com
`--trace-symbol` e o mapa de ligação. Usa `harbour.o`,
`-lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -lrt`. As bibliotecas
fornecem `ppcomp.o`, que continua responsável por `hb_compInitPP`.
Os mapas ficam na área temporária. Os provedores, as exclusões e os
hashes do build ficam no JSON. [Ligação de C](link.py) · [Ligação do 07](../07-declarations/build.py) · [Dados](results/observations.json)

O reprodutor usa o checkout atual e cria duas subáreas vazias sob
`/tmp/hb-up08.XXXXXXXX`. O trap limpa a área privada em sucesso,
erro, HUP, INT e TERM. Cache, objetos, fontes alterados e saídas
ficam na área temporária. O inventário herdado de 04 verifica HEAD,
índice, status, fontes e arquivos locais e ignorados antes e depois.
Os PRGs reais são lidos diretamente do checkout e compilados até C.

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
