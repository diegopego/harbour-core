# config/beos · Lote 01

Ferramentas GNU com caminhos e bibliotecas específicos de BeOS.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### gcc.mk

Usa gcc/g++ como base, ar rcs para arquivo estático e DY_RULE com soname DYN_NAME_CPT e dois links de compatibilidade.

[Fonte · 1–54](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/gcc.mk#L1-L54) · [config/beos/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/libs.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### global.mk

Define gttrm e lib*.so. Separa strip -S de arquivos de biblioteca da opção -s para ligação conforme HB_BUILD_STRIP.

[Fonte · 1–15](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/global.mk#L1-L15) · [config/beos/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/gcc.mk)

### libs.mk

Usa /system/lib. Sob RTL escolhe ncurses por padrão e acrescenta root e network além das dependências opcionais.

[Fonte · 1–25](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/libs.mk#L1-L25) · [config/beos/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/beos/gcc.mk) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk)
