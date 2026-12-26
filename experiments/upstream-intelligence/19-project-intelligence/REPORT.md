# Relatório do Marco 19

O Marco 19 conserva as consultas intramódulo do 18B e acrescenta visões
SQLite de projeto com catálogo, inversas, candidatos, atualização
incremental e seleção consultável do linker. O recorte real cobre
unidades RTL simples, classes, blocos, STATICs, includes compartilhados
e integração Harbour/C. O teste liga os binários experimentais e
inspeciona seus objetos. Os programas reais não são executados.

## Arquitetura e evidência

O build de referência e o instrumentado partem dos arquivos oficiais.
O patch consolidado é aplicado diretamente a arquivos individuais em
/tmp. O índice consulta as gerações imutáveis validadas pelo compilador.
Uma única transação publica os membros da visão. Reedições de CH e
sombreamento invalidam as unidades que observaram o header ou a
ausência correspondente. A consulta local a uma unidade independente
continua disponível enquanto a visão de projeto espera atualização.

A captura executou alvos individuais do Make de RTL com Linux/GCC,
diretório de saída temporário e `-MD`. Os wrappers registraram os argv,
cwd, status e hashes de diagnósticos de Harbour e GCC. As receitas C
registram defines, ordem de includes e seleção de objeto estático ou
dinâmico. O replay de Alert recompilou com as opções Make observadas,
observador ligado e saídas temporárias, e confirmou igualdade de C
gerado com a captura. A execução foi isolada e identifica a
configuração Linux/GCC escolhida pelo experimento. A configuração que
produziu as bibliotecas preexistentes permanece desconhecida.

A observação de `hbmk2 -traceonly -run- -gtstd` confirmou que o comando
planejado usa `-n2`, geração C, GCC e um grupo de bibliotecas do Core.
Essa sondagem não executou os comandos que exibiu. A prova de linker
é o ensaio reproduzido com linha real de GNU ld, trace, contribuição no
mapa, símbolo ELF final, identidade do arquivo e objeto do provedor.
[Arquitetura](ARCHITECTURE.md) · [Contrato](CONTRACT.md)
· [Sondagem hbmk2](results/hbmk2-planning.txt)

## Aceitação

| Controle | Resultado |
| --- | --- |
| Unidades Harbour relacionadas e recursão cruzada | Os dois links da fixture Cycle confirmam o fornecedor Harbour da outra unidade. Antes do link, as mesmas chamadas têm apenas candidatos. |
| STATICs homônimas | Dois símbolos locais e destinos distintos por unidade. |
| Público ambíguo, desconhecido e tomada de referência | Duas candidatas coexistem sem resolução. Externo ausente conserva abstenção. Chamada e referência têm papéis distintos. |
| Mesmo objeto e bibliotecas A/B | Em gc0 e gc3, as duas ordens ligam o mesmo arquivo de objeto a provedores diferentes. |
| Alert | As quatro ocorrências reproduzidas apontam aos wrappers em colorind.c e gtfunc.c. A chamada C interna de hb_gtAlert seleciona gtapi.o. |
| Controles independentes | HB_STRREPLACE em Alert seleciona strrepl.c. A fixture InlineProbe confirma uma definição C embutida no PRG. |
| CH compartilhado e sombreamento | Cada edição recompila duas unidades e reutiliza a independente. |
| Mudança de declaração, remoção e perfis | Edição recompila só a unidade afetada. Remoção reutiliza as restantes. gc0 e gc3 convivem em visões distintas. |
| C, header e evidência de link | Edições de C, header, objeto e archive invalidam as seleções correspondentes. A consulta local Harbour continua atual e a histórica retém o link anterior. |
| Mensagem e instalação | Em tgetlist, SETTLE tem origem em 163 e 206. O AddMethod expandido tem argumento de referência ligado à implementação. A classe do receptor e o destino do envio permanecem inconclusivos. |
| Falha, transporte e interrupção | Regressão do 18B cobre compilador inválido, manifesto divergente, concatenação de coletas, truncamento, falha de escrita e interrupção. O teste de projeto interrompe a transação de publicação e recupera a visão anterior. |
| Coleta atrasada, reabertura e histórico | Reserva ultrapassada é rejeitada. A paginação e a inversa são consultadas por novo processo. Consultas antigas exigem snapshot explícito. |
| Paridade e repetição | Referência, instrumentado desligado e ligado coincidem nas 18 receitas da regressão, nos status, diagnósticos e produtos públicos. Tabelas Bison, códigos de token e projeção lógica conferem. |

Os gabaritos explicitam os positivos e as abstenções. As asserções não
encontraram ligação falsa no recorte que verificam. A amostra do Core
mede cobertura observada, sem um gabarito de todos os seus usos.
[Gabaritos](GABARITOS.md) · [Reprodutor](reproduce.sh)

## Uso cotidiano e fronteiras

Uma consulta de manutenção pode abrir a declaração, ver chamadas ou
tomadas de referência, selecionar o contexto de build e chegar ao
provedor C confirmado. O Codex pode usar o número do snapshot para
paginar, o ID da evidência para reabrir o link, e a CLI local do 18B para
seguir variáveis, proprietários e capturas. Após edição, a reconsulta
força a verificação física e exibe os motivos de abstenção.
[Comandos copiáveis](README.md)

A associação completa de construção da classe, instalação, instância
e despacho continua parcial. Mensagens sem posição única e chamadas
cujas reduções removem o símbolo continuam fora de uma projeção
completa. C e link cobrem a ABI ELF x86-64, GCC, Clang e GNU ld do
ensaio. Os resultados não demonstram resolução PE/Mach-O, bibliotecas
dinâmicas em execução, scripts arbitrários de linker, todos os
modos gc, leitura geral de arquivos de resposta ou equivalência a
todo o contexto do hbmk2. O build real cobre alvos de objeto de RTL.
Os arquivos de entrada C lidos são rastreados por depfile. A descoberta
geral de um header C novo com precedência maior requer observar o
espaço de busca ou repetir a resolução da toolchain. Os espaços de
busca de CH vêm do observador Harbour e têm controle próprio.

A invalidação de link é conservadora para inputs observados. Mudança
no conjunto de arquivos do projeto ou no perfil exige novo snapshot.
A seleção vale apenas para o link observado. A ausência de execução
preserva em aberto inicialização dinâmica, despacho Harbour e
transferência ao driver GT. O tempo entre revalidação e resposta e
as possibilidades de modificação concorrente dos arquivos são limites
da execução sobre um filesystem vivo.

A próxima etapa técnica recomendada é registrar também os caminhos
de busca efetiva do compilador C, depois medir a revalidação
compartilhada entre unidades. A associação de classe precisa de
provas de binding do receptor e da construção, além da referência ao
alvo já observada. Essas sugestões ficam fora da execução do Marco 19.

## Escala e custos em duas áreas limpas

A visão mediu **62 PRGs reais aceitos**, com 61
coletas novas, 1 geração reutilizada de regressão e
zero recusas no recorte de escala. Observou 3195 chamadas e
tomadas de referência físicas. As coletas novas importaram
1539 declarações locais, 6667
referências locais e 202 dependências por geração.
Essas contagens são observações, sem estimativa de cobertura do Core inteiro.

O recorte de Make registrou 26
invocações para dez alvos de objeto e
46 produtos intermediários, objetos
e arquivos de dependência. A aceitação de projeto também observou uma
compilação inválida deliberada, com diagnóstico e membro recusado.

| Medida | Faixa |
| --- | ---: |
| Preparação dos compiladores, s | 10,64–10,84 |
| Primeira atualização do recorte, s | 9,30–9,39 |
| Coleta por unidade p50 / p95, ms | 2,77–2,97 / 447,83–504,33 |
| Ingestão por unidade p50 / p95, ms | 16,99–17,07 / 118,00–128,13 |
| Consulta por processo p50 / p95, ms | 101,88–105,21 / 122,89–132,56 |
| Resposta de consulta p50 / p95, bytes | 1017 / 3487 |
| Atualização por edição de CH, ms | 27,86–28,34 |
| Atualização por sombreamento de CH, ms | 27,44–28,75 |
| Atualização por mudança de declaração, ms | 19,54–19,59 |
| SQLite ao final, MiB | 16,62–16,62 |
| Transporte das coletas novas na escala, MiB | 14,93–14,93 |
| Pico Python / pico filho observado, MiB | 72,98–73,14 / 84,66–84,68 |

Os percentis de consulta são empíricos de 21 invocações por rodada.
Consulta inclui inicialização do processo, SQLite, verificação de
atualidade e serialização. O custo de coleta tem cauda longa.
As três maiores coletas da primeira rodada foram de `tbrowse.prg`,
`tget.prg` e `listbox.prg`.
A ingestão e a verificação de entradas da visão também crescem
com a quantidade de fatos e unidades. Não houve perfil por
função C que permitisse atribuir porcentagens a um mecanismo do
observador. O pico filho mede o maior valor reportado para filhos
e não representa a soma de memória concorrente.

Ao fim de cada rodada ficaram 107
gerações válidas, 11 snapshots
e 9 contextos de build. SQLite
passou em `integrity_check` e em `foreign_key_check`. A projeção
lógica coincidiu, assim como os inventários, incluindo
869 arquivos ignorados e o staging.
[Medições](results/summary.json) · [Evidência integral](results/evidence.json.gz)
· [Exemplos reais](results/examples.jsonl)

## Histórico e publicação

Base aprovada do 18B `372ebafd94e5c620e9e9d877c143355a36fd4566`.
A configuração declarada por Diego foi GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.

- Especificação do Marco 19 em `ef0d9894de`. [Commit](https://github.com/diegopego/harbour-core/commit/ef0d9894de)
- SHA da implementação validada e publicada `49043c175c9f8c35f075b74fa90a7e1fd47193d8`.
  [Commit](https://github.com/diegopego/harbour-core/commit/49043c175c9f8c35f075b74fa90a7e1fd47193d8) · [Reprodutor na revisão validada](https://github.com/diegopego/harbour-core/blob/49043c175c9f8c35f075b74fa90a7e1fd47193d8/experiments/upstream-intelligence/19-project-intelligence/reproduce.sh)
- O commit de evidências acrescenta este relatório, os resultados das
  duas rodadas e a referência à revisão validada.
  [Branch publicado](https://github.com/diegopego/harbour-core/tree/experiment/upstream-19-project-intelligence/experiments/upstream-intelligence/19-project-intelligence)
