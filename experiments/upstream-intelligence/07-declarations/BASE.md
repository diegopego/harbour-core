# Base e proveniência

A branch parte do Upstream 06 publicado em
`20cc2cd1ecbc15fe1f328ad2fa6ba43e4c933add`, conferido no fork.
O checkout estava em `f862a42cc9` na branch de 06, com o índice
limpo e somente uma diferença em relação à publicação, a especificação
da raiz. Essa ponta local foi preservada. Os bytes da especificação
foram registrados em commit separado na branch de 07 e são iguais aos
de `SPEC.md`, SHA-256
`3c0d8313a78426a561356fa5a53d1ca8830477d1f94bf8a568b433de2540d594`.
[Upstream 06 publicado](https://github.com/diegopego/harbour-core/tree/20cc2cd1ecbc15fe1f328ad2fa6ba43e4c933add)

O remoto Harbour Core confirmou
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Os arquivos versionados
em `src`, `include` e `config` coincidiram com essa revisão.
Cada PRG e CH real aberto foi conferido contra o blob do Core.
A declara Harbour 3.2.1dev `r2612110204` e tem SHA-256
`fe46562251289a5a7585f39489b10b7b1676fb21396133c86512fa6471fd2ca0`,
o mesmo do 06. O build original é anterior à revisão dos fontes e as
flags completas de sua construção são desconhecidas. O relink com
`harbour.o` e os arquivos estáticos reproduziu A byte a byte.
[Tabela de hashes e versões](results/observations.json) · [Base do 06](../06-compiler-pp/BASE.md) · [Core oficial](https://github.com/harbour/core/tree/4b1fbdf964b8520ccd3a03d710512e50df682f53)

| Executável | Componentes substituídos |
| --- | --- |
| A | Harbour Linux/GCC instalado no checkout |
| B | `ppcore.o` com o mecanismo físico de 03–05 e a captura de retornos do 06 |
| C | PP de B com transporte explícito de sequência, `complex.o`, `harboury.o` e `hbmain.o` instrumentados |
| D | `harboury.o` regenerado da gramática oficial sem instrumentação |

B reproduziu inclusive o SHA-256 do executável com proveniência do 06,
`d64565a08df5d60dec73cb52d922b294ab779797cc194cc10ec996e0e14146b7`.
As ligações usaram `harbour.o`, os objetos temporários quando
aplicável, `-lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -lrt`.
Conferimos os membros `ppcore.o`, `pptable.o`, `ppcomp.o`,
`complex.o`, `harboury.o` e `hbmain.o` contra os objetos do build
e o mapa de provedores e exclusões em cada ligação. O PP recebeu
`hb_compInitPP` e o callback `hb_pp_CompilerSwitch` do build local.
Os patches anteriores foram aplicados por referência com fuzz zero.
Os comandos e os provedores efetivos estão no código e no JSON.
[Ligação](build.py) · [Resultados](results/observations.json)

Foi usado GCC 13.3.0 com `-std=gnu99 -O2 -g0 -Wall -Wextra -Werror`,
GNU ld 2.42, Python 3.12.3 e Bison 3.8.2. O parser versionado foi
gerado com Bison 3.0.2. Comparamos o parser recém-gerado sem
instrumentação com os arquivos oficiais antes de instrumentar a
gramática. Entre dez tabelas e 110 códigos de token compartilhados,
a diferença observada foi o valor de `yydefgoto[0]`, que passa de
`-1` a `0` para o símbolo aumentado `$accept`. A aceitação
ocorre antes de uma transição por esse não terminal. O parser com
localizações repetiu as tabelas e a numeração dessa regeneração.
Em C, o lexer inclui o cabeçalho da mesma geração. Em D, o lexer
do build usa a interface sem localizações. A comparação operacional
de D com A cobre todos os perfis. O gerador histórico 3.0.2 ficou
fora da reprodução. As dependências usadas na reprodução estavam
disponíveis. [Comparação de tabelas e hashes](results/observations.json)

Os comandos usaram `-q0 -n -p<output>/ -p+ -gc3 -o<output>/`, com
`-iinclude` para os PRGs reais e opções específicas registradas
por perfil. O ambiente usa locale C, TZ UTC, regras embutidas e
defines dinâmicos. Os perfis reais fornecem o caminho relativo do
PRG com a raiz como diretório de trabalho. Cada grupo A/B/C/D
recebe o mesmo argumento de entrada e o mesmo caminho de saída.
Os produtos de uma execução são movidos para liberar a saída para
a próxima comparação. Nenhum PRG foi executado.

O reprodutor cria uma área `/tmp/hb-up07.XXXXXXXX` com duas
subáreas inicialmente vazias, redireciona os temporários e o cache,
desliga o bytecode Python e limpa sua área em sucesso, erro e
nos sinais HUP, INT e TERM. Reutiliza o inventário do 04 para
conferir status, índice, HEAD e conteúdo de arquivos rastreados,
locais e ignorados. Nesta execução, 869 arquivos ignorados foram
conferidos. A execução padrão compara os resultados publicados.
[Manifesto de repetição](results/repeat.json)

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
