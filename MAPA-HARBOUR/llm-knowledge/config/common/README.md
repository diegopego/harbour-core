# config/common · Lote 01

Receitas compartilháveis de ferramentas. BSD delega as duas entradas Zig a esta pasta.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### watcom.mk

Adapta arquivos estáticos para wlib e -+ por objeto. LD_RULE usa listas separadas por vírgula e cláusulas NAME, FILE e LIB. Há ajuste de BIN_EXT para destino Linux com outro host.

[Fonte · 1–109](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/watcom.mk#L1-L109) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### zig-noauto.mk

Sob HB_COMPILER_ORI distingue -target explícito e HB_ZIG_TARGET. Sem alvo herda CPU do host, com alvo exige HB_CPU. Para CPU distinta e nome vazio exporta HB_BUILD_NAME, usando 64 para x86_64.

[Fonte · 1–24](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig-noauto.mk#L1-L24) · [config/bsd/zig-noauto.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/zig-noauto.mk) · [config/common/zig.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig.mk)

### zig.mk

Seleciona zig cc ou zig c++, omite -c sob --analyze e propaga HB_ZIG_TARGET a CFLAGS, LDFLAGS e DFLAGS. Usa zig ar e delega DY_RULE a create_dynlib.

[Fonte · 1–104](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig.mk#L1-L104) · [config/bsd/zig.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/zig.mk) · [config/common/zig-noauto.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig-noauto.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)
