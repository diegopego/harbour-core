# Base e ambiente

A branch `experiment/upstream-13-function-references` parte de
`experiment/upstream-12-codeblock-captures`, SHA
`1e815e14b94ad67b8183f4af581da45521297b3c`, conferido no fork
`diegopego/harbour-core` com `git ls-remote --heads origin`.
`SPIKE-MAIN.md` e [SPEC.md](SPEC.md) são idênticos em bytes. Seu SHA-256
é `6ab1941ffc497c04f8c2bf3dc1a0646a0a78da0f21a63c7cade439e5eb675709`.

`src`, `include`, `config` e `Makefile` coincidem com Harbour Core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Os PRGs e CHs efetivamente
abertos para as duas unidades reais também foram conferidos contra os
blobs do Core. O build local identifica Harbour 3.2.1dev `r2612110204`.
As flags originais de sua construção são desconhecidas. A ligação
experimental de referência reproduz os bytes do executável oficial.
[Core fixado](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Base do Upstream 12](../12-codeblock-captures/BASE.md)

| Variante | Executável |
| --- | --- |
| A | `bin/linux/gcc/harbour` intacto |
| B | Observador do Upstream 12 reconstruído por referência |
| C | B com observação de ocorrências de chamada, conversões, emissão e associação |

Ferramentas usadas na reprodução são GCC 13.3.0, GNU ld 2.42, Bison
3.8.2, Python 3.12.3, GNU patch e GNU binutils. O build temporário
liga com `harbour.o`, `libhbcplr.a`, `libhbpp.a`, `libhbnortl.a`,
`libhbcommon.a`, `-lm` e `-lrt`. Os mapas confirmam fornecedores
únicos dos símbolos verificados, a origem de `ppcomp.o` no arquivo
oficial e a exclusão de membros substituídos. Os mapas brutos ficam na
área temporária. Os fornecedores e os hashes das entradas, do parser
gerado, das bibliotecas, dos objetos instrumentados e dos executáveis
constam em `build`. [Registro de build e ligação](results/observations.json)

C recompila `harboury.c` para receber a localização nativa do
identificador e observar a conversão em referência. `exproptb.c`
inclui `hbexprb.c` e observa o consumo da expressão no gerador e
o resultado de reduções nativas. `hbmain.c` observa os objetos
selecionados, a escrita em `pFunc` e a leitura final. `hbcomp.c`
observa a desalocação da expressão, inclusive o caminho de limpeza
de erros. C reutiliza o PP e o lexer de B. Bison recebe
`-d -o harboury.c harbour.y`. As tabelas e os códigos dos tokens
coincidem em B e C. GCC usa `-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`,
`-include bindings.h` e, em C, `-include calls.h`. A instrumentação
preserva as estruturas do Core e as assinaturas públicas.

O reprodutor usa `mktemp -d /tmp/hb-up13.XXXXXXXX`, com limpeza em
`EXIT`, `HUP`, `INT` e `TERM`. As rodadas usam subdiretórios
inicialmente vazios. Os produtos, os logs brutos, os caches e os
temporários ficam nessa área. Status, índice e conteúdo dos arquivos
rastreáveis e ignorados são conferidos antes e depois. A compilação
usa `-q0 -n -p<output>/ -p+ -gc3 -o<output>/`. Os casos reais
acrescentam `-iinclude`, o perfil `extopt` usa `-ko` e
`raiz-opcao` usa `-dFRAGMENT=get`. Só os dois executáveis derivados
de `direct.prg` foram executados. A compilação deles usa o `hbmk2`
local, `-trace` para conferir o caminho do Harbour A e `-gtstd`.
