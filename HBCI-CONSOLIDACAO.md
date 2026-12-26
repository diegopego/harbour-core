# HBCI · Uso, manutenção, fluxo de dados, tipagem e contratos

Memória técnica e adendo proposto ao PLANO-HBCI.md · Versão 1

**Recorte.** A partir do pedido de Diego sobre as formas de trabalhar com o HBCI até a conversa sobre rastrear o valor de `x` entre funções, inferir tipos e expressar contratos. Este texto reúne as decisões e os exemplos por tema. As condições de prova e os controles adicionais sugeridos aqui servem para transformar as ideias em experimentos verificáveis.

**Situação.** A referência operacional da conversa é o [Marco 20, HBCI 0.1.0](https://github.com/diegopego/harbour-core/tree/a392eeaca4aaf1228b682b391ded2b0fb2faf730/experiments/upstream-intelligence/20-operational-tooling). As etapas 21–45 pertencem ao plano diretor. As etapas 46–55 são uma proposta de pesquisa sujeita à revisão. Este documento preserva o plano e as autorizações existentes. Nenhuma etapa nova começa automaticamente.

## 1. Decisões a preservar

| Assunto | Encaminhamento |
|---|---|
| Documentação final | Entregar na etapa 45 três guias complementares, usando a versão estabilizada e exemplos executados. |
| Uso durante o desenvolvimento | Diego pode experimentar as versões intermediárias. A experiência dele é bem-vinda e não é pré-requisito para avançar. |
| Autonomia | Astra organiza os ciclos e revisa evidências. Sol escolhe e executa investigações, testes e correções dentro da autorização. Diego pode voltar ao fim de cada cinco etapas. |
| Material experimental | Explorar primeiro o repositório Harbour, inclusive bibliotecas, utilitários, exemplos e testes em PRG e CH. Criar controles mínimos para lacunas e combinações difíceis. |
| Validação | Associar cada capacidade a uma tarefa concreta de manutenção e a um caso em que a ferramenta deva limitar sua resposta. |
| Autoridade da linguagem | Observar as decisões do Harbour oficial. Preservar o vínculo entre evidência, revisão, receita, perfil e origem física. Evitar uma segunda implementação da linguagem. |
| Evolução | Manter a entrega operacional da etapa 45. Avaliar depois uma linha de pesquisa de análise interprocedural, tipos e contratos. |

## 2. As três formas de trabalhar com o HBCI

O pedido inicial usou a expressão “duas formas”, mas descreveu três experiências. As três devem sobreviver à consolidação. A ressalva posterior de Diego fixa o momento da entrega dos guias definitivos na versão final do plano atual.

### 2.1. Guia para trabalhar com o Codex por prompts

Preparar prompts completos para copiar e colar, organizados por tarefa e por dificuldade. Incluir investigações exploratórias (spikes), leitura de sistemas desconhecidos, manutenção, diagnóstico, análise de impacto, proposta de refatoração e validação posterior. Distinguir os prompts de consulta daqueles que autorizam edição.

Cada prompt deve indicar o objetivo, o projeto e perfil, como verificar a atualidade, o escopo autorizado, a resposta esperada, como tratar ambiguidades e o que validar no fonte. Incluir exemplos em que o Codex precisa abandonar uma hipótese incorreta. Usar o HBCI preferencialmente nas consultas semânticas suportadas e recorrer ao fonte quando necessário. Preservar buscas textuais para comentários, mensagens, literais e documentação.

**Exemplo de intenção para o guia futuro.** “Investigue a alteração da assinatura de uma função. Separe chamadas, tomadas de referência e candidatos dinâmicos. Identifique os consumidores confirmados e as lacunas do índice. Mostre arquivo, posição e justificativa. Não altere o código.”

### 2.2. Guia de linha de comando

Ensinar instalação, diagnóstico, configuração de projeto e perfil, primeira indexação, atualização após edição, consulta por posição e por identidade, navegação entre módulos, dependências de CH, impacto, seleção de build, histórico, paginação e recuperação de erros. Incluir o significado dos estados, códigos de saída e limites de cobertura. Usar exemplos com o Core e uma aplicação externa.

Cada sequência deve começar em estado conhecido e terminar com uma verificação objetiva. Incluir saídas reais e comandos copiáveis. Confirmar a sintaxe na versão entregue. O [README do Marco 20](https://github.com/diegopego/harbour-core/blob/a392eeaca4aaf1228b682b391ded2b0fb2faf730/experiments/upstream-intelligence/20-operational-tooling/README.md) é uma referência inicial.

### 2.3. Guia de uso programático, preferencialmente em Harbour

Entregar programas Harbour completos com comando de compilação, execução, tratamento de erros e resultados esperados. A primeira via a avaliar é consumir a saída JSON da CLI instalada em um processo separado. Verificar no ambiente final o uso de `hb_processRun()` e `hb_jsonDecode()`, incluindo caminhos com espaços, argumentos, stdout, stderr, código de saída, JSON inválido, perfil ambíguo, paginação e mudança de snapshot.

Avaliar uma biblioteca Harbour que encapsule o protocolo público. Esta interface foi imaginada na conversa e ainda precisa de desenho e validação.

```harbour
oIndex := HBCI():New( cProjeto )

oIndex:Update()

aRefs   := oIndex:References( "MinhaFuncao" )
aCalls  := oIndex:Callers( "MinhaFuncao" )
aImpact := oIndex:Impact( "include/cliente.ch" )
```

A API deverá distinguir referências de variáveis, chamadas de funções e tomadas de referência. Uma lista simples pode ocultar ambiguidade, paginação ou cobertura parcial. Avaliar um resultado que preserve esses metadados. Não depender de tabelas SQLite privadas. O compromisso é entregar o guia programático. A biblioteca acima continua opcional.

**Critério comum proposto.** Resolver uma mesma pergunta pelos três caminhos. Usar a mesma revisão, receita e snapshot e comparar identidade, posições, evidência e limites. Se um caminho responder “desconhecido”, explicar a razão. Publicar fonte integral e instruções testadas. Não documentar uma API conceitual como disponível.

## 3. O próprio Harbour como laboratório de manutenção

O repositório oferece diversidade suficiente para o Sol escolher experimentos sem que Diego tenha de inventar tarefas. A generalização para décadas de aplicações comerciais Harbour e Clipper permanece uma hipótese a testar.

| Universo | Perguntas e materiais |
|---|---|
| src/rtl | Funções, classes, codeblocks, compilação condicional e passagem de PRG para C. |
| src/rdd | Drivers, campos, seleção e troca de áreas, aliases, camadas Harbour/C. |
| include | Regras, traduções, diretivas, escopos e composição de identificadores pelo PP. |
| contrib | Bibliotecas e consumidores, dependências, herança, abstrações e perfis distintos. Incluir hbnf, hbtip e hbhttpd entre as sementes. |
| utils/hbmk2 | Aplicação extensa em Harbour, fluxo entre funções, manipulação de dados e configuração de projetos. |
| utils/hbtest | Gabaritos de comportamento, operações e fronteiras da linguagem. Separar teste de compilação de teste de execução. |
| tests e exemplos | Construções raras, programas independentes, Main homônimos e casos intencionalmente inválidos. |

### Experimentos de análise e refatoração

| Experimento | O que medir e preservar |
|---|---|
| Renomear LOCAL | Ficar no vínculo escolhido, preservar homônimos, capturas e ocorrências sem origem editável única. |
| Alterar assinatura | Identificar chamadores, referências, argumentos omitidos, variádicos, encaminhamento e dependências não resolvidas. |
| Extrair função de rotina extensa | Descobrir entradas, saídas, variáveis capturadas, efeitos colaterais, retornos antecipados e condições de saída. |
| Mover função entre módulos | Examinar visibilidade STATIC, símbolos públicos, dependências, colisões, mudança de provedor e linkedição. |
| Alterar classe ou método | Mapear herança, redefinições, instalação, seletores e receptores possíveis. Distinguir envio de destino efetivo. |
| Modificar regra de CH | Separar quem inclui o arquivo, quem expande a regra e quais operações resultam em cada perfil. |
| Substituir API | Comparar consumidores, convenções de argumentos e retornos, usos indiretos e compatibilidade de tipos. |
| Investigar código possivelmente inutilizado | Buscar consumo local, externo e dinâmico. Zero ocorrências observadas não autoriza remoção. |
| Alterar fronteira Harbour/C | Acompanhar chamada, tabela, wrapper, objeto, biblioteca e seleção. Identificar o primeiro elo sem prova. |

**Protocolo.** Registrar antes o propósito da mudança e o gabarito independente. Indexar, consultar e guardar evidências. Simular a alteração em fixture ou arquivo individual isolado autorizado. Recompilar, reindexar e comparar os vínculos preservados, alterados e perdidos. Conferir diagnósticos e regressões. Igualdade de comportamento exige evidência própria. Uma refatoração legítima pode alterar os bytes gerados. A paridade byte a byte do observador compara o mesmo fonte e receita com instrumentação desligada e ligada.

Preservar os originais e o checkout. Não executar aplicações reais. Respeitar as autorizações do ciclo para fixtures dinâmicas. Esta frente autoriza planejamento e validação controlada quando o ciclo permitir. Não constitui autorização para refatoração automática do Core.

## 4. Matriz permanente de casos extremos

Manter esta matriz entre ciclos. Para cada caso registrar construção, combinação, origem, revisão, perfil, pergunta, gabarito, observado, omissão, falso positivo, justificativa e status. Separar casos positivos, negativos, ambíguos e reservados. Não exigir que todo caso termine em resolução definitiva.

| Dimensão | Casos a investigar |
|---|---|
| Variáveis | LOCAL, STATIC de função e de módulo, THREAD STATIC, MEMVAR, PRIVATE, PUBLIC, PARAMETERS, FIELD, homônimos e troca de vínculo na mesma posição. |
| Parâmetros e argumentos | Valor, referência explícita, opcionais, posições omitidas, NIL explícito, variádicos, encaminhamento e efeitos observáveis no chamador. |
| Escopos | Função, procedimento, módulo, bloco, aninhamento, ocultação, tempo de vida, escopo dinâmico e acesso após o retorno. |
| Codeblocks | Curtos, estendidos, aninhados, retornados, armazenados, enviados como argumento, executados indiretamente, parâmetros próprios e detached locals. |
| Pré-processador | Defines, remoções, redefinições, escopos do PP, includes condicionais, comandos, traduções, concatenação, recursão e limites, expansão em cadeia e relações muitos-para-muitos. |
| Funções | Públicas, STATIC, recursão direta e mútua, chamadas entre PRGs, referências sem chamada, chamadas indiretas, destinos externos e resultados encaminhados. |
| Classes | Herança simples e múltipla, polimorfismo, classes derivadas, mensagens, ACCESS, ASSIGN, INLINE, DELEGATE, métodos instalados e receptores dinâmicos. |
| Dados | Arrays, hashes, objetos, elementos mutáveis, compartilhamento, aliases e diferença entre reassociar uma variável e alterar o objeto apontado. |
| Bancos | FIELD, aliases qualificados ou calculados, área corrente, mudança de área, comandos traduzidos e acesso dinâmico a campos. |
| Código dinâmico | Macrocompilação, macroblocks, composição de texto, compilação de programas, HRB, carga, execução, descarga e fonte virtual. Distinguir esses caminhos de Eval e dos blocos comuns. |
| Integração nativa | C emitido em gc0–gc3, C embutido, assembly quando comprovado, HB_FUNC, API da VM, objetos, relocações, bibliotecas e provedores alternativos. |
| Controle | Ramos, laços, sequências, tratamento de erros e exceções, retornos antecipados, execução condicional e código inalcançável. |
| Concorrência | Threads, dados compartilhados, isolamento de estado, ordem de efeitos e diferenças entre execução concorrente e simples intercalamento de teste. |

### Combinações prioritárias

1. **Captura + mutação + retorno + chamada entre módulos.** O exemplo da conversa precisa de uma ponte pública para chamar uma função STATIC a partir de outro módulo, ou de um chamador no próprio módulo da função STATIC.

```harbour
// produtor.prg
FUNCTION ObterOperacao( nValor )
   RETURN CriarOperacao( nValor )

STATIC FUNCTION CriarOperacao( nValor )
   LOCAL bOperacao := {| nFator | nValor *= nFator }
   RETURN bOperacao

// consumidor.prg
FUNCTION Executar( bOperacao )
   RETURN Eval( bOperacao, 2 )
```

Perguntas para o teste — Quem cria e mantém a captura? O que duas avaliações do mesmo bloco compartilham? O que muda ao criar duas instâncias? Qual código altera o valor? Identificar quadro, descritor e ocorrência antes de inferir efeitos.

2. **Nome calculado + receptor + mensagem + retorno.**

```harbour
cMetodo := ObterNomeMetodo()
xResultado := __objSendMsg( oObjeto, cMetodo, xValor )
```

Comparar nome literal, conjunto finito de nomes e texto vindo de dados externos. Separar candidato, destino estaticamente justificado e destino observado em uma execução.

3. **Regra de CH + referência + alias + chamada entre PRGs.** Uma regra introduz a chamada e encaminha um argumento por referência. Alterar o perfil do PP e verificar se origem, efeitos e dependentes se atualizam juntos.

4. **Classe + callback + dado compartilhado.** Um método recebe um bloco que altera elemento de hash referenciado em outro módulo. Diferenciar criação do bloco, invocação, identidade do dado e possíveis caminhos sem execução.

## 5. Da cadeia de chamadas à cadeia de valores

Diego perguntou se seria possível rastrear o valor de `x`, inclusive quando argumentos e retornos atravessam arquivos e continuam participando de outras operações. Esta é a motivação central da proposta posterior à etapa 45.

### 5.1. Gabarito original de Diego

Pseudocódigo reproduzido como foi apresentado. A intenção era estudar o fluxo. A ausência de declaração explícita de a e x não era o objeto da pergunta.

```text
procedure main()
local b := 1
a := myfunc(b)
? a + 20
return

function myfunc(p)
x := myfunc1(p)
return x

function myfunc1(p)
return p + 1
```

Para isolar o fluxo, a versão de controle declara a e x como LOCAL. Manter uma variante independente com nomes não declarados para estudar resolução dinâmica em outro teste. Não transferir automaticamente conclusões da versão LOCAL para essa variante.

```harbour
PROCEDURE Main()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   ? a + 20
   RETURN

FUNCTION MyFunc( p )
   LOCAL x := MyFunc1( p )
   RETURN x

FUNCTION MyFunc1( p )
   RETURN p + 1
```

### 5.2. Três perguntas distintas

- **Grafo de chamadas.** Quem chama quem? Main chama MyFunc, que chama MyFunc1.
- **Fatia retrospectiva (backward slicing).** Para explicar x, percorrer a atribuição, o retorno de MyFunc1, a operação p + 1, os dois parâmetros distintos e a definição de b.
- **Fatia prospectiva (forward slicing).** Alterar o retorno de MyFunc1 pode afetar x, o retorno de MyFunc, a e a expressão a + 20. Preservar o caminho de retorno correspondente ao chamador correto.

| Ponto do caminho | Tipo esperado nesta chamada | Valor esperado | Evidência necessária |
|---|---|---:|---|
| Main.b | Numeric | 1 | Definição literal |
| MyFunc.p | Numeric | 1 | Primeiro argumento de Main |
| MyFunc1.p | Numeric | 1 | Encaminhamento do parâmetro de MyFunc |
| MyFunc1 p + 1 | Numeric | 2 | Operação numérica com operandos conhecidos |
| Retorno de MyFunc1 | Numeric | 2 | Retorno normal no caminho analisado |
| MyFunc.x | Numeric | 2 | Resultado da chamada atribuído a x |
| Retorno de MyFunc | Numeric | 2 | Leitura de x |
| Main.a | Numeric | 2 | Resultado devolvido ao ponto de chamada |
| Main a + 20 | Numeric | 22 | Operação final, antes da apresentação |

Esse é um resultado esperado de pesquisa para a versão controlada. Depende de confirmar os destinos das duas funções, os vínculos, o caminho normal e as operações aplicáveis. O número 22 é o valor da expressão, não o retorno de Main. A inferência de Numeric nesta chamada não restringe universalmente todas as chamadas de MyFunc.

**Controles propostos.** Dividir as funções entre três PRGs. Invocar MyFunc também com outro número para detectar mistura de contextos. Trocar o segundo argumento literal da soma interna, introduzir um retorno alternativo e depois um destino externo sem evidência. O analisador deve reduzir a precisão quando necessário. Testar recursão com critério de convergência. Não produzir uma cadeia aparentemente exata quando um elo não foi demonstrado.

**Caso de diagnóstico.** Trocar b por .T. e preservar a cadeia. Sob a semântica usual dos operandos primitivos, a combinação Logical + Numeric é incompatível. Um diagnóstico útil identifica a origem Main.b, os dois argumentos, a operação em MyFunc1 e o caminho potencialmente atingido. Não propagar um retorno numérico normal como se essa operação tivesse sido bem-sucedida.

### 5.3. Segundo gabarito — Cliente, hash e uso em cadeia

```harbour
// clientes.prg
FUNCTION ObterCliente( nCodigo )
   LOCAL hCliente := ConsultarBanco( nCodigo )
   RETURN hCliente

// vendas.prg
FUNCTION TotalVenda( nCodigo )
   LOCAL hCliente := ObterCliente( nCodigo )
   LOCAL nDesconto := CalcularDesconto( hCliente )
   RETURN nDesconto

// financeiro.prg
FUNCTION CalcularDesconto( hDados )
   RETURN hDados[ "credito" ] * 0.10
```

O resultado de ConsultarBanco chega à variável local de ObterCliente, passa pelo retorno, chega à variável homônima de TotalVenda, atravessa o argumento de CalcularDesconto e chega ao acesso à chave credito. O produto da multiplicação retorna para nDesconto e depois para o chamador de TotalVenda.

A cadeia pode ser útil mesmo sem conhecer o valor inicial. O uso da chave e a operação revelam uma exigência daquele caminho. Ainda faltam provas de que ConsultarBanco retorna um hash, de que a chave existe e de que o conteúdo admite multiplicação. Não inferir tipos pela convenção de nomes h, n, c ou l.

Perguntas permanentes para o HBCI e o Codex:

- De onde vem este valor e quais retornos intermediários o transportam?
- Para onde é encaminhado? Que condições determinam o percurso?
- Quais funções podem modificá-lo, direta ou indiretamente?
- Onde o retorno é consumido, encaminhado ou ignorado?
- Se mudar a estrutura do hash, quais consumidores da chave poderão ser afetados?
- Esta referência escapa ao escopo onde foi criada? Quem mais compartilha o objeto?

## 6. Análises que dão suporte a essas perguntas

| Técnica | Papel no HBCI |
|---|---|
| Grafo de chamadas (call graph) | Chamadores, destinos, chamadas indiretas, referências sem execução e recursão. |
| Grafo de fluxo de controle (CFG) | Ordem possível de execução, testes, desvios, saídas e caminhos excepcionais. |
| Cadeias de definição e uso (def-use) | Quais atribuições podem alcançar uma leitura e quais leituras dependem delas. |
| Análise de fluxo de dados | Propagar informação, combinar ramos e distinguir valores desconhecidos de caminhos inviáveis. |
| Análise interprocedural | Mapear argumentos para parâmetros, retornos para seus consumidores e efeitos para o chamador. |
| Análise de aliases | Reconhecer nomes e caminhos de acesso que podem compartilhar armazenamento. |
| Análise de escape | Identificar valores ou referências que sobrevivem ao escopo ou escapam para outro consumidor. |
| Análise de efeitos colaterais | Distinguir leitura, escrita, mutação de conteúdo, efeitos possíveis, efeitos necessários e desconhecidos. |
| Fatiamento de programa (program slicing) | Selecionar causas e consequências, incluindo dependências de dados e controle. |
| Análise de destinos possíveis (points-to) | Conjuntos de objetos, referências e funções que podem alcançar uma operação indireta. |
| Interpretação abstrata | Investigar aproximações conservadoras para tipos, constantes, intervalos e efeitos sem precisar enumerar todas as execuções. |

### Arquitetura de pesquisa

```mermaid
flowchart TD
    A[Compilador oficial e observador] --> B[Fatos com origem e perfil]
    B --> C[Grafo de chamadas]
    B --> D[Fluxo de controle]
    B --> E[Definições e usos]
    C --> F[Fluxo interprocedural]
    D --> F
    E --> F
    F --> G[Tipos e valores]
    F --> H[Aliases e efeitos]
    G --> I[Verificação de contratos]
    H --> I
    I --> J[Diagnósticos e consultas do Codex]
```

A implementação pode usar uma representação intermediária derivada dos eventos oficiais. Uma posição física pode produzir vários eventos e uma redução pode perder a origem de uma operação. Antes de inferir algo, verificar se os fatos necessários sobreviveram. Se houver lacunas, investigá-las no componente oficial.

Uma camada de análise estática requer algoritmos próprios e regras de transferência. A restrição de Diego continua válida. Não reimplementar lexer, gramática, PP, resolução de nomes, despacho ou VM. Reaproveitar decisões oficiais, documentar as hipóteses, versionar o subconjunto de operações modelado e conferir as previsões contra compilador e VM em testes autorizados. Uma operação sem modelo adequado deve produzir incerteza explícita.

## 7. Tipagem inspirada em TypeScript e F#

### 7.1. O que já existe no Harbour

A revisão de referência possui produções AsType e StrongType na [gramática oficial](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/harbour.y#L341). A [documentação de -w3](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/doc/en/compiler.txt#L227-L231) descreve avisos de tipagem. É necessário auditar por testes a sintaxe aceita, os diagnósticos efetivos e as informações que sobrevivem às fases da revisão utilizada. Não presumir que a documentação comprova toda a implementação.

### 7.2. Inferência inicial e refinamento por ramo

```harbour
LOCAL nTotal := 100
LOCAL cNome  := "Diego"
LOCAL lAtivo := .T.
LOCAL aItens := {}
```

Estudar respectivamente Numeric, Character, Logical e Array como tipos iniciais. Uma atribuição posterior, uma referência compartilhada ou uma chamada com efeitos pode alterar o conhecimento. Um array vazio não determina sozinho o tipo de seus futuros elementos.

```harbour
LOCAL x := ObterValor()

IF HB_ISNUMERIC( x )
   ? x + 10
ELSEIF HB_ISSTRING( x )
   ? Upper( x )
ENDIF
```

O refinamento por fluxo (type narrowing) exige identificar o predicado efetivo e garantir que x permaneça válido até o uso. Ao sair dos ramos, considerar todas as alternativas que realmente chegam ao ponto de encontro, inclusive a possibilidade de nenhum predicado ter sido verdadeiro.

### 7.3. Uniões e relação entre entrada e saída

```harbour
FUNCTION ObterValor( lOpcao )
   IF lOpcao
      RETURN 100
   ENDIF
   RETURN "Indefinido"
```

Para entradas lógicas e retornos normais, uma representação inspirada no TypeScript seria `ObterValor(boolean): number | string`. Essa notação é explicativa. O código Harbour permanece inalterado.

```harbour
FUNCTION Processar( x )
   IF HB_ISNUMERIC( x )
      RETURN x + 1
   ENDIF
   IF HB_ISSTRING( x )
      RETURN Upper( x )
   ENDIF
   RETURN NIL
```

Preservar, quando demonstrável, a dependência entre entrada e saída. Numeric leva a Numeric, Character leva a Character e os demais valores chegam a NIL nesse exemplo sob os predicados usuais. Uma união geral perde informação que uma chamada específica pode recuperar.

### 7.4. Tipagem gradual

```harbour
FUNCTION Calcular( nValor )
   RETURN nValor * 2
```

Investigar a possibilidade de acrescentar opcionalmente uma intenção do tipo Numeric → Numeric em metadados ou na sintaxe oficial já suportada. Distinguir anotação declarada, requisito sugerido pela operação, inferência e checagem em execução. Decidir futuramente como tratar a fronteira entre trechos tipados e dinâmicos. Preservar o código legado.

### 7.5. Relações polimórficas inspiradas em F#

```harbour
FUNCTION Identidade( x )
   RETURN x
```

A relação ilustrativa é `Identidade : 'T -> 'T`. O argumento pode variar entre chamadas e o resultado acompanha cada uma delas.

```harbour
LOCAL n := Identidade( 123 )
LOCAL c := Identidade( "ABC" )
LOCAL l := Identidade( .T. )
```

Objetivo de inferência nas três chamadas — Numeric, Character e Logical. Testar se os resultados permanecem separados quando a ordem das chamadas muda.

```harbour
FUNCTION Aplicar( bOperacao, x )
   RETURN Eval( bOperacao, x )
```

A assinatura conceitual é `Aplicar : ('T -> 'U) * 'T -> 'U`. Em `LOCAL c := Aplicar( {| n | Str( n ) }, 123 )`, investigar se a identificação do bloco e de Str permite concluir Character para o retorno normal. Preservar as possibilidades de efeito, falha e destino desconhecido. A inspiração em F# não determina adoção integral de Hindley–Milner.

### 7.6. Casos que impedem inferências ingênuas

```harbour
FUNCTION Alterar( x )
   x := "Alterado"
   RETURN NIL

PROCEDURE Testar()
   LOCAL nValor := 10
   Alterar( @nValor )
   RETURN
```

O valor de retorno NIL é independente do efeito sobre o argumento. Com destino confirmado e a escrita alcançada, o tipo de nValor pode mudar de Numeric para Character. Comparar com passagem sem @ e com um destino desconhecido. O evento A sozinho comprova fornecimento de referência, não uma escrita pelo chamado.

```harbour
LOCAL a := { 1, 2, 3 }
LOCAL b := a
b[ 1 ] := "ABC"
```

Investigar a identidade compartilhada do array. A mutação do primeiro elemento é observável por a e b. Comparar com substituir b por outro array. Aplicar controles equivalentes a hashes, objetos e capturas.

## 8. Contratos inspirados em Eiffel

Pré-condições descrevem obrigações do chamador. Pós-condições descrevem garantias ao retornar normalmente. Invariantes descrevem propriedades esperadas nos pontos relevantes do ciclo de vida de um objeto. Definir esses pontos antes de instrumentar uma verificação.

**Sintaxe hipotética da conversa.** Este bloco ilustra uma intenção futura e não deve ser copiado como Harbour compilável.

```text
FUNCTION Sacar( nSaldo, nValor )
   REQUIRE HB_ISNUMERIC( nSaldo )
   REQUIRE HB_ISNUMERIC( nValor )
   REQUIRE nValor > 0
   REQUIRE nValor <= nSaldo

   LOCAL nResultado := nSaldo - nValor

   ENSURE RESULT >= 0
   ENSURE RESULT == nSaldo - nValor
   RETURN nResultado
```

Com `LOCAL nSaldo := 100` e `nSaldo := Sacar( nSaldo, 150 )`, a pré-condição proposta seria violada. Preservar o valor de entrada ao raciocinar sobre a pós-condição, especialmente quando houver mutação e passagem por referência. Adicionar testes de igualdade com o saldo, zero, valor negativo e entrada desconhecida.

```harbour
FUNCTION Dividir( nA, nB )
   RETURN nA / nB
```

Para a divisão numérica comum, investigar a sugestão de operandos numéricos e divisor diferente de zero, com resultado numérico no retorno normal. Operadores sobrecarregados, tratamento de erros e comportamento dinâmico precisam de qualificação. Uma condição deduzida de um uso não se torna automaticamente uma obrigação pública da função.

| Natureza da afirmação | Como apresentá-la |
|---|---|
| Contrato declarado | Identificar autor, localização, versão e escopo de validade. |
| Contrato inferido | Mostrar a operação e a hipótese que motivaram a sugestão. |
| Propriedade demonstrada estaticamente | Informar premissas, conjunto de caminhos cobertos e limites do modelo. |
| Propriedade observada em execução | Vincular a uma execução, parâmetros, versão e build. Evitar generalização. |
| Propriedade desconhecida | Explicar o primeiro elo sem evidência e como investigá-lo. |

Uma mesma propriedade pode ser declarada e ainda estar sem prova. Registrar separadamente sua origem, seu estado de verificação e um eventual contraexemplo.

## 9. Encaixe no plano diretor

| Ciclo | Ênfase complementar, sem alterar automaticamente o escopo vigente |
|---|---|
| 21–25 | Inventariar exemplos extremos em bibliotecas, utilitários e testes. Reservar casos reais para validação posterior. |
| 26–30 | Preservar proveniência, escopo e transformação do PP. Verificar impacto em comandos e expansões. |
| 31–35 | Reunir evidências de argumentos, vínculos, escopos, classes, aliases e efeitos. Experimentar manutenção de aplicações. |
| 36–40 | Separar chamada, seleção, código dinâmico, passagem entre linguagens e execução. Capturar evidências que permitam investigar cadeias entre módulos. |
| 41–45 | Fazer estudos de refatoração controlada, validar a CLI e entregar os três guias definitivos da versão. |
| 46–55 | Proposta posterior para análise estática avançada. Reavaliar dependências e viabilidade após o ciclo 5. |

A entrega dos guias na etapa 45 permanece válida ainda que as pesquisas futuras não sejam autorizadas. Documentar futuramente os recursos novos na versão em que forem demonstrados.

### Proposta de ciclo 6 · Etapas 46–50

| Etapa | Investigação | Demonstração sugerida |
|---|---|---|
| 46 | Auditar a infraestrutura de tipagem existente | Matriz de construções aceitas e diagnósticos reais com e sem -w3. Identificar o que pode ser observado diretamente. |
| 47 | Representação intermediária e grafo de fluxo de controle | Mostrar ramos, junções, laços, retornos antecipados e origem física. Explicitar lacunas introduzidas por reduções. |
| 48 | Definições que alcançam usos e inversas | Distinguir duas atribuições, um ramo que redefine o valor, um homônimo e uma leitura sem definição comprovada. |
| 49 | Argumentos e retornos entre funções e PRGs | Reproduzir a cadeia de x nos dois sentidos e o caso do hash credito. Separar dois chamadores, incluir referência, argumento omitido e recursão. |
| 50 | Propagação de constantes e efeitos | Demonstrar o resultado 22 sob premissas explícitas, invalidá-lo quando uma premissa mudar e distinguir retorno, escrita em argumento e mutação de objeto. |

### Proposta de ciclo 7 · Etapas 51–55

| Etapa | Investigação | Demonstração sugerida |
|---|---|---|
| 51 | Inferência sensível ao fluxo | Refinar x por predicados reconhecidos, combinar ramos, invalidar refinamento após mutação e diagnosticar o caso .T. + 1. |
| 52 | Uniões, refinamento e polimorfismo | Exercitar ObterValor, Processar e Identidade com chamadas de tipos diferentes. |
| 53 | Arrays, hashes, objetos, codeblocks e aliases | Acompanhar compartilhamento, escape de captura e Aplicar com Eval. Preservar desconhecimento quando o alvo variar. |
| 54 | Pré-condições, pós-condições e invariantes | Testar Sacar e Dividir. Separar declaração, inferência, prova, violação e observação. Começar com metadados externos quando útil. |
| 55 | Validação integrada em código real | Casos reservados no repositório, diagnóstico com cadeia causal, falsos positivos, omissões, desempenho, impacto no Codex e recomendação de continuidade. |

### Horizonte de adoção

1. **Analisador externo.** Explorar inferência e diagnósticos com o código Harbour existente.
2. **Verificador opcional no build.** Permitir políticas explícitas de aviso e erro após validar precisão e compatibilidade.
3. **Extensão experimental do compilador.** Somente com decisão posterior e autorização específica, pesquisar mudanças de sintaxe ou integração de tipagem gradual e contratos. Preservar a compatibilidade com o legado como objetivo de projeto.

## 10. Registro para as próximas revisões

- Para cada capacidade, qual pergunta real de manutenção passou a ter resposta? Qual caso continua inconclusivo?
- A resposta aponta a origem, a cadeia de evidência e a primeira fronteira desconhecida? Distingue hipótese, possibilidade, necessidade e ocorrência observada?
- Uma edição altera somente os fatos dependentes? Mistura dados de perfis, snapshots, invocações ou execuções diferentes?
- As três interfaces retornam conclusões coerentes? O custo em tempo e volume de contexto é adequado ao Codex?
- Os casos reservados foram preservados e os resultados negativos permaneceram visíveis?
- Ao fim da etapa 45, os três guias existem, estão completos, incluem exemplos testados e podem ser usados sem reconstruir esta conversa?

**Regra de continuidade.** Levar esta memória à próxima revisão de ciclo, comparar com o relatório publicado e incorporar ao plano ativo apenas o que for deliberado. O pseudocódigo de Diego permanece como primeiro gabarito da frente de fluxo interprocedural. O marco operacional não depende da conclusão dessas pesquisas.
