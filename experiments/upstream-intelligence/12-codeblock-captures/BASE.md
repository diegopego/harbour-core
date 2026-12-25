# Base e ambiente

A branch parte do Upstream 11 publicado no fork `diegopego/harbour-core`,
SHA `8f39656cb7d17cc354350f5267d83f1a8adfa498`, confirmado por
`git ls-remote origin`. A edição local de `SPIKE-MAIN.md` foi
versionada no commit separado `98655ab43fc2e60a47b8e2ef4c3def431fbc28a4`.
A cópia [SPEC.md](SPEC.md) tem os mesmos bytes, SHA-256
`2f34092aa6db6aaed645e93db670151ca4d993b07d0830914addc1010c358345`.

`src`, `include`, `config` e `Makefile` coincidem com Harbour Core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. O coletor também confere
contra os blobs dessa revisão todos os PRGs e CHs lidos nos casos reais.
O build local declara Harbour 3.2.1dev `r2612110204`. As flags originais do
build são desconhecidas. A ligação temporária de referência reproduz
o executável intacto byte a byte. [Core oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Base do Upstream 11](../11-static-bindings/BASE.md)

| Variante | Executável temporário ou de referência |
| --- | --- |
| A | `bin/linux/gcc/harbour` intacto. SHA-256 `fe46562251289a5a7585f39489b10b7b1676fb21396133c86512fa6471fd2ca0`. |
| B | Observador do Upstream 11 reconstruído por referência. |
| C | B com observação de declarações de bloco, passagens, resolução e descritores. |

As ferramentas são GCC 13.3.0, GNU ld 2.42, Bison 3.8.2, Python 3.12.3,
GNU patch e GNU binutils. A reconstrução usa o `harbour.o` e os arquivos
`libhbcplr.a`, `libhbpp.a`, `libhbnortl.a`, `libhbcommon.a` existentes e
liga com `-lm -lrt`. O controle de execução usa o `hbmk2` existente, com
`-trace` verificando o caminho do Harbour A e `-gtstd` selecionando a
saída de terminal.

C recompila `harboury.c` para observar ações nativas, `hbmain.c` para
observar os objetos selecionados e a tabela gerada, e `exproptb.c` com
`hbexprb.c` para ligar o parâmetro nativo à geração adiada. O arquivo
`ppcore.c` é a única unidade recompilada adicionalmente em relação ao
delta do 11. O transporte herdado registra a sequência de `CBSTART`,
mas deixa a chave sem raiz. O acréscimo lê a origem no mesmo ponto em
que o PP oficial insere a chave e confirma qual token chega à sequência
de retorno. C reutiliza o lexer e o objeto `hbcomp.o` de B.

O Bison usa `-d -o harboury.c harbour.y`. As dez tabelas e os códigos
dos tokens de B e C coincidem. Os objetos usam
`-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`, com `-include bindings.h`
nas três unidades do compilador e `-DUP03_OUTPUT -DUP03_PHYSICAL`
no PP. Os patches são aplicados com fuzz zero. A ligação registra os
provedores únicos de símbolos e a exclusão dos membros substituídos.
A ABI do Core e as estruturas nativas são preservadas. Os dados
publicam os hashes, as dependências, as flags e a verificação dos mapas
em `build`. Os mapas brutos ficam na área temporária. [Dados de build](results/observations.json)

Cada execução usa `mktemp -d /tmp/hb-up12.XXXXXXXX`, com limpeza no
`EXIT` e em `HUP`, `INT` e `TERM`. O reprodutor desativa bytecode,
redireciona caches e temporários e compara status, índice e conteúdo
dos arquivos locais, rastreados e ignorados. As rodadas iniciam em
subdiretórios vazios. Os casos do Core são lidos do checkout e compilados
até C. As invocações usam `-q0 -n -p<output>/ -p+ -gc3 -o<output>/`.
Os PRGs reais acrescentam `-iinclude` e o perfil alternativo de Alert
acrescenta `-undef:HB_CLP_UNDOC`.
