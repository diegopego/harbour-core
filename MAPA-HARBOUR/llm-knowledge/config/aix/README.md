# config/aix · Lote 01

Ligação em etapas e bibliotecas de sistema do AIX.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### gcc.mk

Escolhe gcc ou g++. Em aix_ld acumula objetos relocáveis em __applnk__.o, percorre bibliotecas com aix_ld_hblib e só então liga SYSLIBS. DY usa -shared -Wl,-G.

[Fonte · 1–96](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/gcc.mk#L1-L96) · [config/aix/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/libs.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### global.mk

Define all sobre first, lib e .so para dinâmicas, gttrm e -s em LDSTRIP e DYSTRIP para all ou bin.

[Fonte · 1–12](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/global.mk#L1-L12) · [config/aix/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/gcc.mk)

### libs.mk

Em VMMT=yes aponta para /usr/lib/threads. Sob RTL considera xcurses, X11, PCRE, z e pthread conforme configuração. Acrescenta m e rt fora da guarda RTL.

[Fonte · 1–39](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/libs.mk#L1-L39) · [config/aix/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/aix/gcc.mk) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk)
