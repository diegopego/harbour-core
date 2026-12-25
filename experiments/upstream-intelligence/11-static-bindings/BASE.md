# Base e build

A branch parte do Upstream 10 publicado no fork
`diegopego/harbour-core`, SHA `f65019d4b6e226bc5231eba4d22ddd0b41d0d85c`.
O SHA foi confirmado por `git ls-remote origin`. A edição local de
`SPIKE-MAIN.md` acompanhou a troca de branch e foi registrada no commit
separado `5c2a5663885e457f1aeca633d83165cc1e671777`. A cópia
[SPEC.md](SPEC.md) tem os mesmos bytes, SHA-256
`ff09ab60f04f7fa8f46154878f767ee791488dc3be2190d0eb5ea0c1f379f9ba`.

`src`, `include`, `config` e `Makefile` coincidem com Harbour Core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Cada PRG e CH lido nos
casos reais foi conferido contra o blob dessa revisão. O build local
declara Harbour 3.2.1dev `r2612110204` e antecede a revisão dos fontes.
A ligação de referência reproduz o binário A byte a byte. As flags
originais desse build são desconhecidas. [Core oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Base do Upstream 09](../09-local-bindings/BASE.md)

| Variante | Executável |
| --- | --- |
| A | Harbour intacto do checkout, SHA-256 `fe46562251289a5a7585f39489b10b7b1676fb21396133c86512fa6471fd2ca0` |
| B | Observador de vínculos do Upstream 09, reconstruído pelo módulo original |
| C | B com os deltas de STATIC e consumo de referência do Upstream 11 |

O coletor reutiliza os controles auxiliares de 09 ao reproduzir B e C.
C recompila três unidades de B. `harboury.c` recebe a sequência de
`RefArgument` e marca a expressão sintética que recebe o inicializador.
`hbmain.c` observa inserção, seleção, retirada da identidade e emissão
de referência. `exproptb.c`, com seu include `hbexprb.c`, liga a
referência emitida à instrução que a consome. O objeto de `hbcomp.c`
de B, o PP de 08 e o lexer de 07 são compartilhados.

GCC 13.3.0, GNU ld 2.42, Bison 3.8.2 e Python 3.12.3.
Bison usa `-d -o harboury.c harbour.y`. As dez tabelas geradas e os
códigos de token coincidem em B e C. GCC usa
`-std=gnu99 -O2 -g0 -Wall -Wextra -Werror -include bindings.h`
nos objetos novos, com os includes de Core, 07, 09 e 11. Os patches
têm fuzz zero. A ligação recebe `harbour.o`,
`ppcore.o`, `complex.o`, `harboury.o`, `hbmain.o`, `hbcomp.o`,
`exproptb.o` e `-lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -lrt`.
Os mapas e `--trace-symbol` confirmam provedores únicos e exclusão
dos membros substituídos. Os mapas brutos são temporários.
[Versões, hashes, flags e verificações de ligação](results/observations.json)

As invocações usam `-q0 -n -p<output>/ -p+ -gc3 -o<output>/`.
As unidades reais usam `-iinclude`. O perfil `sem-undoc` acrescenta
`-undef:HB_CLP_UNDOC`. Nos controles herdados, `double.prg` usa
`-w2` e `partial.prg` usa `-dFRAGMENT=Tail`. O código de produção
é lido do checkout e compilado até C. O `hbmk2` executa apenas
os controles sintéticos de persistência e de slots.
