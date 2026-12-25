# Base e proveniência

A branch parte do Upstream 08 publicado em
`43c6b684b337c1d7f1b6e54a53ecdb174b2ddfd8`, confirmado com
`git ls-remote` em `origin` no fork `diegopego/harbour-core`.
A ponta local de 08, `333186041b`, tinha somente a atualização
de `SPIKE-MAIN.md` em relação à base publicada. Os bytes foram
recuperados dessa ponta e registrados separadamente em `bef6188264`.
A especificação na raiz e [SPEC.md](SPEC.md) coincidem byte a byte.
SHA-256 `a89eb1b7b12304729eb7650e32f80e607fe4d291599bd1c50b4918bfb3480861`.

`src`, `include`, `config` e `Makefile` coincidem com Harbour Core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Cada PRG e CH lido nos
casos reais foi conferido contra seu blob nessa revisão.
O build local declara Harbour 3.2.1dev `r2612110204` e antecede
a revisão dos fontes. A usa o binário local de SHA-256
`fe46562251289a5a7585f39489b10b7b1676fb21396133c86512fa6471fd2ca0`.
A ligação de referência reproduz A byte a byte. As flags completas
do build original são desconhecidas. [Core oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53) · [Base do 08](../08-composite-origins/BASE.md)

| Variante | Origem |
| --- | --- |
| A | Binário Harbour intacto do checkout |
| B | Variante C do Upstream 08, construída pelo mesmo módulo de ligação |
| C | B com observação nativa de declaração, expressão e resolução |
| D | Controle de 07 com parser regenerado e interface original |

GCC 13.3.0, GNU ld 2.42, Python 3.12.3 e Bison 3.8.2. As flags
C são `-std=gnu99 -O2 -g0 -Wall -Wextra -Werror` com includes
do checkout e dos observadores. A camada de PP reutiliza as flags
de 08. Bison usa `-d -o harboury.c harbour.y`. Os patches usam fuzz
zero. Dez tabelas do parser e os códigos de token de C coincidem
com os de B. O controle herdado de 07 confronta a regeneração com o
parser versionado, inclusive a diferença em `yydefgoto[0]` para
`$accept`. D mantém paridade com A nos oito perfis.

O linker recebe `harbour.o`, os objetos experimentais seguidos
de `-lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -lrt`. Os mapas
e `--trace-symbol` verificam provedores únicos e exclusões dos
membros substituídos. Os objetos locais de `hbcomp` e
`exproptb` também foram conferidos contra os membros do arquivo
estático. [Hashes, flags, provedores e exclusões](results/observations.json)

| Unidade temporária | Justificativa |
| --- | --- |
| `ppcore.c`, `complex.c` | Reutilizam os mecanismos de proveniência e entrega PP → lexer de B |
| `harbour.y` | Entrega a localização nativa de cada `IdentName` nas ações de declaração e criação da expressão |
| `hbmain.c` | Observa a lista efetiva de locais, a função registrada e o retorno da busca já usada pelo gerador |
| `exproptb.c` e seu include `hbexprb.c` | Transportam a expressão nativa aos pontos de geração e registram a fusão já feita pelo compilador |
| `hbcomp.c` | Encerra a identidade da expressão nos caminhos de liberação e descarte |

Os perfis reais usam a raiz do checkout como diretório de trabalho,
`-iinclude`, regras embutidas e nenhum define adicional. Todos os
perfis usam `-q0 -n -p<output>/ -p+ -gc3 -o<output>/` com a mesma
entrada e saída para A/B/C/D. As exceções nas fixtures são `-w2`
em `double.prg` e `-dFRAGMENT=Tail` em `partial.prg`. O executável
do controle de renomeação usa `hbmk2` e somente PRGs sintéticos.

O script cria uma área privada `/tmp/hb-up09.XXXXXXXX` com duas
subáreas inicialmente vazias. Redireciona cache, objetos e saídas,
desativa bytecode Python e limpa somente essa área ao sair,
inclusive em erro, HUP, INT ou TERM. O inventário herdado de 04
compara conteúdo dos rastreados e dos arquivos locais, HEAD,
índice, status e 869 arquivos ignorados antes e depois.
[Manifesto de repetição](results/repeat.json)
