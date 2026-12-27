# HBCI · Ciclo 4 · Fronteiras entre linguagens e execução

A CLI agora encontra candidatos nos archives da receita Linux/GCC sem exigir uma lista de fontes C. Um build explícito pode identificar o membro selecionado. `path` indica o primeiro elo ausente e mostra as evidências posteriores que existem. `observe-runtime --allow-fixtures` executa apenas os controles distribuídos com o HBCI. A execução dinâmica fica fora da coleta estática.

Base aprovada `ae3f422865caacd0eee391019edf44e1e9adf9c5`. O observador parte da revisão oficial `4b1fbdf964b8520ccd3a03d710512e50df682f53`. A configuração declarada por Diego foi GPT-6.2 Sol, effort Light, speed Standard e sem subagentes. A execução sem subagentes é verificável nesta sessão. Modelo, effort e speed ficaram como declarações do operador. Tokens, créditos e duração total da sessão não foram disponibilizados de forma verificável. As medições locais dos processos estão nos JSONs.

## Etapas

| Etapa | Estado | Evidência e limite |
|---|---|---|
| 36 | Demonstrada no recorte após o complemento | Alert sem `--archive` e reserva HB_ATX em `hbregex.o`. O teste identificou C embutido e seleção nos quatro modos gc0 a gc3. A busca automática se limita aos archives ofertados pela receita experimental. O ensaio complementar reaproveitou a receita C de um HBP híbrido e ligou membros do RTL aos respectivos fontes com igualdade de bytes. |
| 37 | Demonstrada no recorte | O mesmo objeto de chamada selecionou `first.c` ou `second.c` conforme a ordem de archives. Sem os provedores o link falhou e a seleção ficou vazia. Um novo header prioritário invalidou o build atual e preservou a consulta local e a prova histórica. |
| 38 | Demonstrada no recorte | Blocos comum, estendido e aninhado usados depois do retorno produziram 34, 35 e 35. Macro produzida por texto constante e calculado, avaliação da expressão e API HB_MACROBLOCK produziram 13, 12, 14 e 5. O LOCAL hospedeiro não foi resolvido na avaliação do controle negativo. As rotas e os descritores foram conferidos nas fontes oficiais. |
| 39 | Demonstrada no recorte | HB_COMPILEFROMBUF produziu dois HRBs com fontes virtuais distintas. HB_COMPILEBUF leu a fixture fonte física e retornou HRB em memória. A carga devolveu um handle, a lista expôs VIRTUALLEAF, a execução produziu 13, 14 e 15 e a chamada de descarga retornou. |
| 40 | Demonstrada no recorte após o complemento | Percursos por posição e ID para PRG→C, PRG→PRG e envio com seletor compilado. O ensaio HRB retorna uma trilha separada para fonte virtual com identidade de sessão. O complemento correlacionou três envios calculados com as respectivas entradas da VM pela identidade da fixture e pela linha compilada. |

[Resultados de link](results/link.json) · [Percursos e ensaios da VM](results/runtime.json) · [Decisões](DECISIONS.md)

## Macrocompilação, codeblocks e VM

O gabarito convencional reteve um LOCAL e um parâmetro distintos. O bloco estendido alterou o LOCAL destacado antes de devolver o resultado. O bloco aninhado foi avaliado em duas etapas após o retorno da função que o criou. Na rota convencional, `HB_P_PUSHBLOCK` leva a aridade e a tabela de locais ao `hb_codeblockNew`. No macrocompilador, um parâmetro do bloco textual é local ao próprio descritor. Um identificador de fora dessa lista gera acesso dinâmico na rota examinada. O parser e o lexer de macro são próprios do Harbour e o tratamento de expressões compartilha implementação com o compilador convencional. [Gramática de macro](../../../src/macro/macro.y) · [Geração e APIs](../../../src/vm/macro.c) · [Construtores de bloco](../../../src/vm/codebloc.c)

A avaliação de `{|| nDifferent}` encontrou a `PRIVATE` ativa e devolveu 7. Já `{|| nValue}` foi construído, mas o `Eval` encontrou a operação NVALUE no manipulador de erro, embora o LOCAL hospedeiro valesse 40. Isso refutou a captura lexical de **esse LOCAL por essa rota textual**. O controle HB_MACROBLOCK exerceu outro produtor. O efeito de combinações que misturem blocos convencionais, macrooperadores e mutações de valores destacados segue inconclusivo. O HBCI não coletou descritores de cada alocação da VM. A análise dos descritores é da revisão oficial e os valores provêm da fixture executada.

## Compilação de programa e registros em execução

HB_COMPILEFROMBUF usa o compilador convencional com um buffer de fonte. HB_COMPILEBUF recebe a receita e a fonte física neste controle. Ambos devolveram bytes de HRB antes da carga. O ensaio registra SHA-256 das fontes e dos HRBs, produtor, modo padrão de carga, lista de funções, status do processo e retorno da descarga. O mapa identifica archives locais usados e o log guarda a receita de hbmk2. A revisão das fontes e os hashes dos produtos preexistentes são evidências distintas. A lista de funções é uma fotografia após a carga. Falta um registro independente por símbolo alterado e confirmação do estado do registro após a descarga. [APIs do compilador](../../../src/compiler/hbcmplib.c) · [Loader HRB](../../../src/vm/runner.c)

A variante Main/MyFunc/MyFunc1 em três PRGs entregou 22. O índice ofereceu a candidata pública MyFunc e o linker selecionou sua unidade no ensaio estático independente. Isso não demonstra um vínculo estático do valor de b com cada uso em MyFunc1. A cadeia de argumentos, parâmetros, retorno e consumidor exige observações ou fatos adicionais por chamada. Os valores 1, 2 e 22 são o gabarito desse caminho, com 22 observado na saída.

No controle de classes, um seletor calculado chamou os corpos marcados Child.Result, Parent.Result e Other.Result. A chamada via Middle entrou no INLINE de Parent e a pilha apresentou MIDDLE:RESULT. Esse par ilustra a diferença entre o corpo alcançado e a identidade que a VM relata no frame. SELF e SUPER foram exercitados no corpo de Child com herança múltipla. O oráculo estático adicional incluiu uma candidata de outro PRG que não participou da execução. Em uma cadeia de 105 classes, a busca de caminhos sinalizou o corte em 100 e conservou a contagem de 105 candidatos. Os detalhes puderam continuar por página. O limite de caminhos continua fixo e a relação entre construtores de unidades diferentes é candidata.

## Regressão e reprodução

| Controle | Resultado |
|---|---|
| Paridade de produtos públicos e projeção léxica | 18/18 receitas históricas com ambos os observadores |
| Core Make | 112/112 aceitos. A execução da bateria aproveitou 74 gerações anteriores e tentou 38 |
| Contrib | 301 descobertos nos dois recortes. 226/301 aceitos com HBCs revisados adicionais e 163/301 na bateria padrão sem esse conjunto |
| PP, classes, escopos, campos e manutenção | Baterias PP, revisão PP e semântica completadas |
| Atualidade, perfis e integridade | Atualização incremental, perfil independente, instalação temporária e controles SQLite da bateria operacional completados |
| Experimentos complementares | Os estudos históricos de manutenção foram reexecutados. A etapa não implementou geração de proposta a partir do índice nem classificação de nomes dinâmicos em strings para edição |

Para a regressão acumulada herdada pelo ciclo 5, execute
`experiments/upstream-intelligence/36-40-runtime/reproduce.sh all`.
O comando executa as sete baterias abaixo em áreas temporárias
independentes e reúne os resultados JSON. A bateria `runtime` inclui os
complementos das etapas 36 e 40 e requer os binários e archives locais
Linux/GCC usados pelo ensaio. O modo `cumulative` mantém o replay das
18 receitas históricas.

```bash
lab=experiments/upstream-intelligence/36-40-runtime
"$lab/reproduce.sh" cumulative
"$lab/reproduce.sh" regression
"$lab/reproduce.sh" semantics
"$lab/reproduce.sh" pp
"$lab/reproduce.sh" pp-review
"$lab/reproduce.sh" contrib
"$lab/reproduce.sh" runtime
```

A indexação dos cinco PRGs da amostra estática levou 120.5 ms. O build nativo do ensaio dinâmico levou 370.8 ms. As duas execuções levaram 4.2 e 2.9 ms. O binário do primeiro ensaio ocupou 2623920 bytes. Os tempos incluem os respectivos subprocessos. O reprodutor dinâmico repetiu a execução em duas áreas limpas com sessões distintas e conferiu igualdade das trilhas HRB e da saída da fixture. Os tempos de amostras diferentes são medidas de escopo, sem comparação de ganho. A primeira tentativa cumulativa foi recusada por usar um nome de área incompatível com a suíte histórica. A repetição com `hb-up19.XXXXXXXX` passou. Os ajustes de receita do ensaio de link e a separação do PRG do ensaio de link do PRG que depende do compilador em runtime estão em PROGRESS.md.

[Regressão operacional](results/regression.json) · [Receitas cumulativas](results/cumulative.json) · [Revisão PP](results/pp-review.json)

## Gradual analyzability and trusted boundaries — evidence and architectural implications

- **Estabelecido estaticamente no recorte.** O compilador identificou chamadas, referências, membros e operações locais. O compilador C e o linker deram o slot, objeto, relocação ou seleção nos contextos observados. Para uma chamada direta, ainda pode faltar ao índice a trilha PP até a expressão ou um endereço P-code para a ocorrência. Isso pertence ao mecanismo atual de aquisição do HBCI.
- **Dependente da execução.** O seletor e o receptor escolhidos em runtime, o alcance de PRIVATE, o texto calculado e o resultado da carga de HRB exigem entradas e sessão. As expectativas do gabarito são premissas experimentais explícitas. A divergência entre rótulo de corpo INLINE e nome de frame em Middle é explicável pelas dimensões distintas dos fatos. A amostra não estabeleceu comportamento para outras instâncias.
- **Possíveis fronteiras confiáveis.** Uma API pode centralizar a macrocompilação ou a criação e descarga de HRB, explicitar entradas e identificar a fonte virtual. Pode também devolver um valor ou bloco sob uma interface estável. A observação de PRIVATE e de capturas mostra que a interface do retorno por si só não cobre todo o estado acessível. Um contrato futuro teria de modelar argumentos por referência, compartilhamento, PRIVATE/PUBLIC, escape de bloco e locais destacados, despacho, carga/registro, código nativo e estado de área de trabalho onde aplicável. Os casos de banco, compartilhamento arbitrário e rollback após descarga ficaram sem evidência neste ciclo.
- **Arquitetura.** Observador oficial, escopo por geração e contexto de build preservam proveniência. O runtime separado mantém o custo da instrumentação dinâmica fora da indexação. A junção entre lista de membros por seletor, stack da VM e corpo nativo ainda está incompleta. A leitura de saídas GNU e dos marcadores das fixtures depende do formato reconhecido. Nenhuma dessas leituras serve por si só para concluir identidade semântica ou segurança de edição.
- **Prioridades futuras.** Primeiro, ligar origem de expressão a endereço P-code e slot com evento oficial. Segundo, capturar por sessão registro e seleção de VM, com identidade do módulo, frame e corpo. Terceiro, experimentar um pequeno contrato externo de efeitos para uma fronteira HRB ou callback depois de validar a proveniência. Os dados atuais não justificam novos flags de linguagem, sintaxe de contratos ou inferência de tipos.

## Histórico

- `27e30fc3cd` especificação e catálogo dos archives, com gc0 a gc3.
- `7a4dd13845` seleção, história e invalidação.
- `26223728c0` rotas de macro e capturas.
- `162d9a7c77` execução explícita de fixtures e HRB.
- O fechamento da etapa 40 inclui este relatório e as trilhas consolidadas.

## Complemento das etapas 36 e 40

O perfil HBP híbrido reuniu PRG e C em Linux/GCC. O comando oficial
`hbmk2 -traceonly` forneceu separadamente os argumentos C e link.
`observe-link --from-hbmk-plan` reaproveitou as unidades revisadas, opções C
e a sequência admitida de bibliotecas. O linker da receita experimental
selecionou o objeto de `planned.c`. O build guarda o identificador do plano
e seus próprios comandos. Archive, link compartilhado e arquivos de resposta
podem aparecer no planejamento. O replay deste complemento cobre executáveis
GCC com argumentos diretos e bibliotecas admitidas. Entradas incompatíveis
recebem diagnóstico.

Alert e HB_ATX passaram pela prova adicional `--prove-source`. A receita
Make oficial reproduziu os bytes dos membros sem DWARF. A compilação de
diagnóstico confirmou o símbolo e os bytes da seção antes de usar a tabela
de linhas para localizar `colorind.c`, `gtfunc.c` e `hbregex.c`.
Para archives com DWARF o observador também consulta diretamente a seção e o
endereço do símbolo no membro selecionado. Se um archive não tiver DWARF e
a reprodução byte a byte não estiver disponível, a prova fica no membro
selecionado, com o motivo registrado.

A fixture de mensagens passou a emitir um identificador antes de cada
envio calculado e a fechá-lo após o retorno. `__FILE__` e `__LINE__`
marcam o sítio na própria expressão. O teste conferiu o mesmo hash
de fonte e a linha da ocorrência de `__objSendMsg` no índice instalado.
Cada envio vinculou receptor e seletor às entradas de corpo e à identidade
de frame informada por `hb_methodName`. O envio Child observou ainda a
entrada aninhada via SUPER. O controle Middle manteve o frame
`MIDDLE:RESULT` e o corpo INLINE de Parent. Essa evidência é da fixture
síncrona, delimitada por sessão. A instrução interna de seleção da VM e
aplicações arbitrárias continuam fora do ensaio.

[Resultado do complemento](results/closure.json)

## Fechamento da cadeia ocorrência → P-code → VM

O protocolo do observador registra a origem PP, a posição de emissão no
buffer e, quando confirmada, a posição final de HB_P_PUSHFUNCSYM após as
transformações do compilador. A confirmação requer que o opcode no offset
final use o mesmo slot. A consulta `path` mostra emissão e resultado final
em fases diferentes. O reprodutor da VM compila a fixture de classes com o
observador em gc0 e liga esse produto C. A VM privada registra o opcode,
o slot e o deslocamento que realmente interpretou no envio calculado.
O teste exige correspondência com o produto coletado e com a linha e o hash
da fixture antes de associar seleção e corpo. A prova de cada envio identifica
sessão, executável, C gerado, revisão, seletor, slot, offset e entradas de
método. O remapeamento de offsets dentro de codeblocks embutidos e a
instrumentação de execuções de aplicações arbitrárias ficam fora desse
ensaio. As restrições de receitas nativas e de archives continuam as do
complemento anterior.

VIRTUALLEAF foi observado com `hb_IsFunction` falso antes da carga,
verdadeiro com cada HRB carregado e falso após a descarga. A prova cobre a
disponibilidade daquele símbolo público. A retenção de entradas internas,
efeitos de inicialização e colisões com outros módulos exigem controles
próprios. As marcas entre PRGs registraram o parâmetro 1 nas duas funções,
o resultado 2 na folha, o retorno intermediário 2, a atribuição de 2 no
chamador e o consumo final 22. Isso descreve a execução do gabarito.

O controle misto usou um bloco convencional retornado por uma função. O
bloco preservou o LOCAL e o texto capturado, avaliou a expressão macro na
invocação e atualizou o LOCAL destacado de 40 para 45 e depois 50. A rota
puramente textual permaneceu com o controle negativo de NVALUE. Esses
feitos observados estreitam a hipótese sem substituição das regras do
compilador ou generalização a outras combinações.

[Resultado da VM e do P-code](results/vm-closure.json)
