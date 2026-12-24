# Spike 03 · Consultas semânticas Harbour pelo shell

**Use B para consultas e prévias assistidas. Reserve C para ligar uma
chamada feita com fragmentos de PP à sua emissão.** B localizou as 14
ocorrências físicas do recorte, provou nove vínculos e apresentou cinco
como candidatos. C localizou as mesmas ocorrências e provou um vínculo
a mais. Pelo shell, o Codex conseguiu consultar dois perfis, manter duas
versões consultáveis, obter o diagnóstico de uma versão inválida e ver
dois usos de uma única edição em `TWICE`. O contraexemplo E9 impede
recomendar qualquer variante para renomeação pública automática.

**Retificação em 24/12/2026.** O avaliador original de B/C comparava
o destino quando havia vínculo. Para candidatos, a matriz histórica
contava o rótulo da resposta. A revisão comparou os conjuntos de
destinos completos nas mesmas 14 ocorrências e confirmou os cinco
conjuntos de B e os quatro de C como exatos no oráculo. A matriz abaixo
mantém as medições originais. [Revisão focal e matriz corrigida](REVIEW.md)

## Revisões e método

| Item | Revisão ou configuração |
| --- | --- |
| Base dos scripts e dos artefatos do Spike 02 | `abd5f5de3a4404c1d5bb518cf8b24d1404f88d5e` |
| Fontes do compilador, consumidores e runtime recompilados | `d91a5b913ce46a6aa37274e9e31f2e374cfb1f02` |
| Ancestral oficial registrado pelo Spike 02 | `c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64` |
| Especificação recebida, blob Git | `6499877a55a758758f944efe4b204c4a696b32aa` |
| Ambiente | Linux x86-64 7.0.0-44, glibc 2.39, GCC 13.3.0, Bison 3.8.2, Python 3.12.3 |
| Build fixado | `HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j12` |
| Perfis | Flags reais de cada HBP via hbmk2. Nos controles nativos mínimos também `-n2 -w3 -q0 -gh` |

Confirmei ancestralidade de `d91a5b91` para `abd5f5de` e igualdade de
`src`, `include` e `tests/ast` nesse intervalo. A comparação de C usa
a mesma revisão experimental, as mesmas bibliotecas e os mesmos inputs
de A/B. O upstream é referência histórica do Spike 02. A reprodução do
Spike 03 é local e não reexecuta o upstream. A sessão não teve declaração
do operador nem telemetria de modelo, esforço, velocidade, tokens ou
créditos. [Spike 02](../spike-02/REPORT.md) · [Protocolo](EXPERIMENTS.md)

As 14 ocorrências do denominador são instâncias de chamadas de rotina
ancoradas a bytes, contando módulo, perfil e multiplicidade. Uma chamada
montada conta uma vez por conjunto de fragmentos. O teste diferencial
original confronta vínculos demonstrados com módulo, escopo e nome
esperados e conta o rótulo dos candidatos B/C. Em A projeto,
o rótulo candidato é conservador porque a trilha sintática infere alvos
por nome e expõe `incomplete:true`. A contagem requer uma âncora
física, então a emissão sem origem em A sessão e as linhas com
`source:null` em A projeto ficam fora das ocorrências encontradas.
Candidato, ambíguo e ausente medem evidências diferentes. As três
variantes compartilham a semântica do Harbour. PPO/PPT, HRB e execução
fornecem controles adicionais às respostas de dois consumidores do mesmo
evento. [Dados por ocorrência](results/measurements.json)

| Variante | Localizadas / 14 | Vínculo demonstrado | Ocorrências rotuladas como candidatas | Ambíguos | Vínculos errados | Ausentes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A sessão v7 | 9 | 9 | 0 | 0 | 0 | 5 |
| A projeto | 12 | 0 | 12 | 0 | 0 | 2 |
| B | 14 | 9 | 5 | 0 | 0 | 0 |
| C | 14 | 10 | 4 | 0 | 0 | 0 |

## Matriz de evidências

| Caso | Observação e consequência |
| --- | --- |
| E1 e P1 | `app.prg:23:24` escreve `Worker()`. PPO e árvore de expressão v7 mostram a chamada. A sessão de rotinas não a inclui. B combina o trace sintático e a árvore existente, mantendo `service.prg` como candidato. P1 também observa o nó antes da redução. O HRB é idêntico ao controle textual com `RETURN 1`. A eliminação vem dessa prova e da execução, além da ausência de `routineUse`. |
| E3 e E11 | `leaf.ch:1:23` liga a `service.prg` no módulo `app.prg` e à estática de `other.prg` nesse módulo. `profile.ch:1:24` liga à pública no `default` e à estática com `-DOWN_WORKER`. As duas versões ficaram abertas e a consulta repetida ao primeiro perfil preservou o resultado. As execuções dos perfis imprimiram `w` e `s`. |
| E4 | `app.prg:8:10` tem duas chamadas expandidas, um intervalo. Referências à definição pública retornaram quatro observações em três intervalos, incluindo o candidato do IIF. A prévia isolada de `TWICE Worker` para `TWICE Spare` recompilou só `app.prg`. O controle executado trocou `8\|1\|wwNIL NIL\|ws\|w` por `8\|1\|ppNIL NIL\|ws\|w`. |
| E5 | Um `)` removido de `edit.prg` gerou `E0020` na linha 5. A base continuou acessível e o candidato consultou `service.prg`, seu módulo íntegro. Corrigir o candidato e derivar a correção diretamente da base deram os mesmos HRBs. Reconstrução sem cache também conferida. O protótipo omite fatos do módulo cujo stream ficou sem commit. |
| E9 | A transação validou as duas edições de rotina e o undo. Ela preservou a chamada direta no corpus fechado de código e deixou observável a mudança do nome público para quem fornece um nome em execução. A tabela abaixo confronta ambos os argumentos em três compilações. |
| E10 | Inserir uma declaração anterior mudou o ID de `N` de 2 para 3. A captura permaneceu ligada à declaração da própria unidade, com slot −1. A âncora de uma versão foi recusada na outra. |
| Novo 1 | As duas chamadas emitidas distinguem estática local e pública externa. O `Worker` do IIF constante continua candidato estático, sem emissão associada. Comentário, string e ramo inativo não viraram chamadas. A variável local homônima manteve outro destino. |
| Novo 2 | O bloco no IIF contém `Worker()` e `n`. A árvore prévia mostra ambos. O local `N` de `Main` tem slot 1. O trecho descartado não produziu evento de captura com slot negativo. O aviso W0032 indica atribuição sem uso. Retirar os operandos no fonte preservou os bytes do HRB e o aviso. A API mostra o identificador de captura potencial com vínculo desconhecido. |
| Novo 3 | A tradução no IIF e o comando ativo montam `WORKER` com `Work` e `er`. PPO e PPT mostram ambas as concatenações. B encontra os dois pares pelo trace e a emissão sem âncora por v7. C associa apenas o par do comando ativo ao uso emitido e à rotina estática. A outra ocorrência mantém destino candidato. Uma edição num intervalo único não representa o nome gerado. |
| Novo 4 | Trocar `Worker` por `Spare` na folha transitiva afetou dois módulos e ambos passaram a usar a pública `Spare`. Reverter devolveu os vínculos e os hashes HRB originais. A análise incremental e a recompilação sem cache tiveram os mesmos fatos e hashes. |
| Reservas | CRLF com dois caracteres multibyte antes de `Worker` conferiu o offset e a coluna em bytes. Um intervalo dentro de UTF-8 foi recusado. Dois locais `N` foram ambíguos por nome e resolvidos pelas posições retornadas. |

Na suíte real `tests/ast/hooks/indexing/index.hbp` usei `use.prg`
e `text.prg` com o HBP original, incluindo os flags de sintaxe e avisos
e o uso de `hbclass.ch`. Um comentário em `use.prg` recompilou um de
dois módulos no caminho incremental. A recompilação independente
reconstruiu ambos e igualou os fatos, diagnósticos e hashes HRB de B e C.
Os exemplos reservados foram executados depois da estabilização da CLI.
O agente conhecia as previsões e tinha montado os arquivos. [Testes](test_query.py)

## Onde a informação se perde

A trilha existente de reduções recebe o ID de concatenação e consegue
recuperar os dois fragmentos via registros `join` do PP. Em
`FunIdentCall`, a gramática entrega ao construtor um nome e só retém
`origin` no caminho convencional. No caso concatenado, essa origem é
zero. A árvore v7 pode carregar o ID do nó e o nome `WORKER`, mas
essa árvore e `routineUse` não carregam o ID da concatenação. Mesmo
somando o P1, ficam dois pares de fragmentos de mesmo nome e uma
emissão sem origem, sem a chave nativa que relacione uma das
ocorrências à emissão. A extensão passa a registrar `join` e
`expansion` no ponto de criação do nome do callee, junto com o nó.
O adaptador consulta os fragmentos do mesmo stream e associa o nó ao
slot observado. A ligação continua restrita ao módulo e à execução do
compilador. [Instrumentação](instrument.py) · [Projeção](query.py#L197)

P1 e a extensão foram compilados separadamente. Nos cinco módulos do
controle, descartei apenas `earlyCall` e `callToken` da comparação
dos streams. Os bytes dos eventos originais, os diagnósticos e cada
HRB foram idênticos. Um executável carregou os HRBs exatos de cada
variante e obteve a mesma saída nos três casos. O carregador usa ligação
local para a entrada `MAIN` porque ele próprio já tem uma rotina com
esse nome. O primeiro ensaio do carregador também precisou vincular
`OutStd` explicitamente. Cada compilador usa o header de build do
controle. Os testes separam caminhos temporários, desativam reuso de
unidades com eventos de relógio e usam o mesmo nome relativo de módulo
em cada comparação. O teste não estima efeitos de caminhos absolutos
em macros de fonte, build timestamps em outro ambiente ou relógio em
projetos que dependem dele. [Controle e medição](measure.py)

## O que a prévia garante

`project_symbols.py` emite `incomplete=True` incondicionalmente em
`_report`. O índice SQLite serializa o relatório comprimido e
`lookup` valida o manifesto e devolve o campo ao cliente. A prévia
de projeto testa nome ocupado ou inválido, origens compartilhadas,
quantidade de definições, nomes marcados em `missing`, grafia e
atualidade dos bytes. Depois recompila e compara HRB normalizado.
`incomplete` continua verdadeiro quando a prévia passa. [Projeto](../../../tests/ast/project_symbols.py#L227) · [SQLite](../../../tests/ast/disk_index.py#L37)

E9 exercitou separadamente `rename_transaction.validate`. Seu
planejador usa a sessão v7, compara vínculos, papéis e deslocamentos e
rejeita origem partilhada incompatível. A validação compara módulos
afetados após normalizar o nome e exige HRB idêntico nos demais. A
normalização lê a tabela HRB v2, troca o nome nos símbolos de rotina
e nos nomes dos blocos de p-code e compara os bytes de p-code, os
flags e as demais entradas. Ela preserva nomes de mensagens,
literais e outros bytes de p-code. O plano não inclui alterações em
argv, arquivos de configuração ou clientes externos. [Planejador](../../../tests/ast/routine_preview.py#L259) · [Transação](../../../tests/ast/rename_transaction.py#L50) · [Normalização](../../../tests/ast/hrb_check.py#L4)

| Execução em cópia privada | argv `Worker` | argv `NextWorker` |
| --- | --- | --- |
| Original | `42\|42` | `42\|missing` |
| Após renomeação validada | `42\|missing` | `42\|42` |
| Após undo | `42\|42` | `42\|missing` |

A lista de consumidores fechada da fixture fornece `Worker` e
`worker`. Após atualizar explicitamente os dois valores para o nome
novo, os dois voltam a produzir `42\|42`. Esse controle fecha apenas
a fronteira declarada daquela lista. O campo `externalName` da CLI
expõe o nome público para investigar essa fronteira. Um valor recebido
por `hb_ExecFromArray` ou por uma macro pode depender de dados que a
consulta estática desconhece. [Fixture e consumidores](cases/dynamic/) · [Execuções e diff](results/measurements.json)

## Custo observado

Medianas em ms. `open` inclui cópia, trace HBP e compilação;
as atualizações incluem nova cópia privada, verificação de dependências
e resolução de projeto. A coluna fria recompila todos os módulos da
mesma versão derivada e usa a mesma instrumentação. A consulta aquecida
mede o método da sessão antes da serialização.

| Operação | n por variante | B | C |
| --- | ---: | ---: | ---: |
| Preparar demo | 9 | 21,480 | 21,861 |
| Referências aquecidas | 90 | 0,034 | 0,033 |
| Atualizar PRG por dependências | 9 | 11,420 | 11,395 |
| Atualizar PRG com cache frio | 9 | 18,078 | 18,177 |
| Atualizar CH transitivo por dependências | 9 | 15,316 | 15,401 |
| Atualizar CH com cache frio | 9 | 17,890 | 18,200 |

A sessão A preparou em 10,114 ms e A projeto em 5,619 ms (n=5 HBP/perfis
pequenos). As consultas quentes ao demo deram 0,002 ms para A sessão e
0,017 ms para A projeto (n=25). O SQLite do demo ocupou 24.576 bytes,
foi criado em 17,404 ms (n=1) e consultado em 1,625 ms (n=25),
incluindo validação. Uma resposta de referências aquecida de B/C teve
2.573 bytes com a serialização Python usada na medição. A sessão A
devolveu 890 bytes e A projeto/SQLite 1.584, com contratos diferentes.
O controle P1 adicionou 482 bytes aos 10.057 do stream de `local.prg`.
C adicionou mais 914. Na compilação isolada de `local.prg`, as
medianas foram 1,230 / 1,166 / 1,138 ms (controle/P1/C, n=9 cada).
A ordem e a variabilidade desses tempos curtos não sustentam inferir
um ganho de desempenho da sonda. [Medições e volumes](results/measurements.json)

RSS da CLI Linux em uma amostra por variante, antes de abrir / uma
versão / duas versões / após liberar ambas, em KiB. B ficou em
23.824 / 23.968 / 24.080 / 24.080 e C em
23.672 / 23.816 / 23.976 / 23.976. O diretório e as referências da
versão são liberados. O RSS do alocador pode seguir no pico após a
liberação. O build limpo de referência levou 15,99 s com 268.760 KiB
de RSS máximo por processo reportados por `time -v`. São medições
de recorte pequeno, sem extrapolação para projetos de grande escala.
[Dados de memória](results/measurements.json)

## Uso pelo agente

Exercitei `rg` e leituras direcionadas com controles no shell e,
separadamente, o cliente JSONL. A ordem alternou entre os métodos e
o agente já conhecia parte do corpus. A tabela tem uma execução por
método e tarefa. Os tempos representam execução de comandos e I/O
no cliente. Julgamento humano e tempo do modelo não foram isolados.

| Tarefa | Shell com leituras e controles | B pelo shell | Evidência auxiliar e lacuna |
| --- | --- | --- | --- |
| Contar usos e intervalos | 5 comandos, 1.212 B, 14 ms | 3 requisições, 4.848 B, 75 ms | `rg` simples trouxe 818 B. PPO/PPT mostraram duplicação e o trace explicou os donos distintos. |
| Resolver o CH nos dois perfis | 6 comandos, 278 B, 542 ms | 4 requisições, 3.328 B, 75 ms | `rg` e HBP deram a hipótese. O executável confirmou `w` e `s`. JSONL indica a declaração e o perfil sem precisar linkar o executável. |
| Simular edição com duas versões | 8 comandos, 351 B, 580 ms | 4 requisições, 4.392 B, 87 ms | Shell copiou os fontes, aplicou a edição e rodou dois executáveis. JSONL mostrou dois usos de `Spare` no filho e `Worker` na base. A saída vem do controle. |
| Delimitar renomeação pública | 2 comandos, 2.674 B, 6 ms | 3 requisições, 2.721 B, 63 ms | As duas leituras mostram o limite estático. Apply, recompilação, dois valores e undo do E9 são controle auxiliar comum, fora dos tempos da linha. |

Os bytes acima são saídas brutas capturadas pelo cliente, com
serialização JSONL padrão usada no tráfego da CLI.
Os requests de B somaram respectivamente 292, 371, 426 e 292 bytes.
O agente leu buscas selecionadas, respostas e o resumo dos testes.
A sessão não mede os bytes efetivamente inseridos no contexto do
modelo após a compactação das ferramentas. O teste explícito incluiu
JSON malformado, bytes esperados divergentes e erro sintático do compilador.
[Comandos e amostras](results/measurements.json) · [Sessão](results/session.jsonl)

## Escolhas da interface e decisão por uso

A API 7.1 do TypeScript mantém o programa anterior acessível após
`snapshot.update`, oferece sobreposição de arquivos e requer descarte
dos snapshots. Objetos derivados de um checker não atravessam snapshots.
A persistência do ID de programa não implica estabilidade de IDs de
símbolos. Adaptei a leitura simultânea, o isolamento da sobreposição,
o escopo dos IDs e o descarte explícito. Harbour usa cópias privadas e
reaproveita unidades completas por hash. A análise e os diagnósticos
são imediatos. A CLI JSONL é própria do experimento. [Anúncio oficial do TypeScript 7.1](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/#snapshots)

| Variante | Consulta pelo Codex | Prévia | Integração futura |
| --- | --- | --- | --- |
| A sessão | Melhor custo para busca de usos emitidos e conhecidos | Referência útil para vínculos de rotinas e transação isolada | Reaproveitar o resolvedor e os eventos existentes |
| A projeto/SQLite | Busca sintática e persistência local com manifesto | Origens e conflitos úteis, com cobertura declarada incompleta | Reaproveitar o trace e a persistência quando o volume justificar |
| B | Primeira opção para rotinas, CH compartilhado, perfis e ocorrências que desaparecem na emissão | Simular edições assistidas e confrontar diagnósticos e destinos por versão | Manter como experimento. Consolidar formatos e validade antes de propor serviço estável |
| C | Acrescenta prova de qual ocorrência de PP concatenada emitiu código | Usar para investigar proveniência composta, com fragmentos visíveis | Considerar somente o evento seletivo se o caso aparecer em projetos reais e passar controles mais amplos |

O protótipo pressupõe HBP confiável, entradas autocontidas, fontes UTF-8,
Linux/GCC e ferramenta fixa durante a sessão. Copia o diretório por
versão. Usa duas sondas de compilador, uma para expressão/emissão e
outra para sintaxe. Em B a associação por origem preserva contagens,
mas não fornece identidade exata entre traces de execuções distintas.
O resumo conta observações e assinala sobreposição possível com uma
emissão sem âncora. C depende do Bison para chegar ao ponto de entrega
do token e da emissão de origem do fork. A integração ampla, listeners
de editor, tratamento de HBX explícito, análise interprocedural de
despacho dinâmico, recuperação sintática parcial no módulo quebrado,
outros ambientes e o custo em escala ficaram fora desta prova.

Eu revisaria a recomendação sobre C se fosse demonstrada, sem novos
eventos, uma correspondência não ambígua entre fragmento e emissão
nos dois callee homônimos, ou se a mudança nativa alterasse p-code,
avisos ou vínculos em uma amostra maior. Para o bloco descartado,
a próxima pergunta é se o compilador consegue observar o vínculo
lexical do operando antes de descartar o escopo sem marcar o local
como usado nem fabricar um slot.

## Revisão independente

1. Rode o fluxo limpo do README e compare `results.json` com
   `results/measurements.json`. Compare categorias, hashes HRB e
   saídas. Tempos e RSS variam entre execuções.
2. Execute o replay e abra o mesmo HBP nas variantes B e C. Consulte
   os dois fragmentos em `cases/new/local.prg` a partir de
   `rg -no --column 'Work,'`. Troque a ordem das duas formas de
   expansão e confira a associação após recompilar.
3. Confira no código da gramática o ponto em que só `origin` passa
   a `hb_compExprNewFunName`. Compare `p1-tree`, `observed-tree` e
   `tree` na área de reprodução. O script gera os dois experimentos
   a partir do mesmo objeto Git.
4. Em E9, compare o diff publicado com a coluna de argv antigo após
   a transação. Em E5, confira a edição inválida e a correção diretamente
   da base. Depois aplique o mesmo protocolo ao HBP de teste de indexação.

A reprodução limpa em Linux terminou com 5.033 testes `hbtest`
aprovados, 19 requisições no replay e testes B/C de snapshots, paridade,
perfis, bytes e transações. Artefatos extensos ficam na área indicada por
`reproduce.sh`. [Reprodução](README.md) · [Resultados](results/)
