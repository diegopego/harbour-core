# Base e proveniência

A branch parte do Upstream 03 publicado no fork em
`6aed5dee51c73cd7af1cf6377ff24ef7e1e1eab8`. A branch local
de 03 continuou em `b7446eb9e0e9bef9afbbf2c2d2af2dde7a0c8c75`.
O índice inicial estava sem alterações staged. A cópia da especificação
na raiz foi incluída por instrução expressa de Diego e tem bytes
idênticos a `SPEC.md`. Os experimentos anteriores foram reutilizados
por referência. [Base publicada](https://github.com/diegopego/harbour-core/tree/6aed5dee51c73cd7af1cf6377ff24ef7e1e1eab8/experiments/upstream-intelligence/03-pp-trace)

O controle de fontes é `harbour/core` em
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. O diff de `src`, `include`
e `config` rastreados estava vazio. O Git blob de `src/pp/ppcore.c`
é `5b1f289969edac54abda5c79405cea4c806b25e7`. Seu SHA-256 é
`c3934c7ad97217b4f9dbf9c1eb689ac9b58317c7825e7c49e0c3464029591289`.
[Fonte oficial](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c)

A sonda pública de 02 liga explicitamente `official.o`, `physical.o` ou
`literal.o`. O mapa e `--trace-symbol=hb_pp_tokenGet` verificam o
provedor do símbolo e a ausência de extração do núcleo de `libhbpp.a`.
O controle em memória compila um adaptador da mesma sonda. A compilação
dos núcleos usa GCC 13.3.0 e
`-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`, com os defines de 03
`UP03_OUTPUT` e `UP03_PHYSICAL` nas variantes.
O cliente usa `-std=c99` com as mesmas opções de otimização e diagnóstico.
A ligação usa `libhbpp.a`, `libhbnortl.a`, `libhbcommon.a`, `libm` e `librt`.
[Sonda de 02](../02-pp-origin/probe.c) · [Hashes e provedores](results/observations.json)

Os binários locais `harbour` e `hbmk2` identificam-se como Harbour
3.2.1dev de 11/12/2026. A sua revisão declarada antecede o controle de
24/12/2026. O compilador independente usa `-q0 -n -p -p+ -gc3` e os
defines do perfil. O `hbmk2` usa `-quiet -gtstd` e destino de build
temporário. Usamos `include/hbverbld.h` e as bibliotecas já instaladas
no checkout. Os hashes fixam os insumos reutilizados. A compatibilidade
foi verificada nas entradas medidas. A revisão declarada e os hashes
dos binários e das bibliotecas não estabelecem as flags originais de
produção nem a igualdade de todos os objetos com os fontes do controle.
[Metadados e saídas](results/observations.json)
