# config/bsd · Lote 01

Alternativas de compilador BSD com bibliotecas de sistema comuns.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### clang.mk

Seleciona clang++ ou clang. No modo cpp a busca textual por clang version 1 pode forçar C. Inferência a revisar para versões com dois dígitos iniciadas por 1. DY_RULE passa soname.

[Fonte · 1–64](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/clang.mk#L1-L64) · [config/bsd/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/libs.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### gcc.mk

Preserva HB_CMP já definido. Caso vazio seleciona g++ ou gcc. Liga com CC, agrega LIBS e SYSLIBS e cria links para a biblioteca dinâmica.

[Fonte · 1–56](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/gcc.mk#L1-L56) · [config/bsd/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/libs.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### global.mk

Define gmake quando o host é BSD. Configura gttrm, extensão .so e políticas separadas de strip para arquivos e binários.

[Fonte · 1–19](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/global.mk#L1-L19) · [config/bsd/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/gcc.mk)

### libs.mk

Procura libslang2.so em /usr/pkg/lib para escolher slang2 ou slang. Inclui caminhos local e pkg sob RTL e acrescenta m fora dessa condição.

[Fonte · 1–42](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/libs.mk#L1-L42) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk) · [config/bsd/gcc.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/gcc.mk)

### pcc.mk

Converte pedido cpp para C e fixa pcc. Verifique o espaço produzido em LD_OUT após -o ao investigar comandos de ligação.

[Fonte · 1–56](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/pcc.mk#L1-L56) · [config/bsd/libs.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/libs.mk) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk)

### zig-noauto.mk

Encaminha a config/common/zig-noauto.mk para tratar CPU e nome da compilação.

[Fonte · 1–1](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/zig-noauto.mk#L1-L1) · [config/common/zig-noauto.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig-noauto.mk)

### zig.mk

Importa config/common/zig.mk para as regras de compilação e ligação Zig em BSD.

[Fonte · 1–1](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bsd/zig.mk#L1-L1) · [config/common/zig.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/common/zig.mk)
