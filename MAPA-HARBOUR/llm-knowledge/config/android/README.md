# config/android · Lote 01

Adapta regras Linux e redireciona a variante ARM.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### clang.mk

Delega integralmente a seleção Clang a config/linux/clang.mk. Siga essa inclusão para encontrar flags.

[Fonte · 1–1](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/clang.mk#L1-L1) · [config/linux/clang.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/linux/clang.mk)

### gcc.mk

Acrescenta --no-undefined e noexecstack a DFLAGS antes de incluir GCC Linux. Examine esta camada se só a ligação dinâmica Android divergir.

[Fonte · 1–3](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/gcc.mk#L1-L3) · [config/linux/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/linux/gcc.mk)

### gccarm.mk

Redireciona para gcc.mk de HB_PLATFORM. Com android passa pela regra local antes da Linux. Não fixa CPU neste arquivo.

[Fonte · 1–1](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/gccarm.mk#L1-L1) · [config/android/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/gcc.mk)

### global.mk

Importa config/linux/global.mk sem redefinições locais. Consulte a receita importada ao investigar convenções de saída.

[Fonte · 1–1](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/global.mk#L1-L1) · [config/linux/global.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/linux/global.mk)

### libs.mk

Importa libs Linux, filtra rt e pthread de SYSLIBS e acrescenta log. Confira a lista já filtrada na ligação.

[Fonte · 1–4](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/android/libs.mk#L1-L4) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk) · [config/linux/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/linux/libs.mk)
