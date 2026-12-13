# Eval e & no Harbour — qual nome uma edição deve atingir?

O programa de referência está em [forms.prg](../../tests/ast/forms/forms.prg),
com [forms.ch](../../tests/ast/forms/forms.ch) e [calls.c](../../tests/ast/forms/calls.c).
Os rótulos da primeira coluna correspondem à [saída esperada](../../tests/ast/forms/expected.txt).
A matriz cobre famílias de sintaxe e os 14 opcodes HB_P_MACRO* da revisão
testada. Combinações de bibliotecas, objetos, dados e opções são abertas.

Os exemplos de semântica usam o modo normal. Com -kn, Eval e as
primitivas de despacho listadas em [dynamic.md](dynamic.md) pertencem
a módulos manuais. A matriz serve para entender o legado e orientar a
extração. Nenhum resultado desta matriz libera Eval num módulo comum.

## Primeiro escolha o símbolo

Considere o trecho do teste com três declarações independentes.

```harbour
LOCAL cFn := "Twice"
PRIVATE Twice := 99
Show( "read-name", &cFn )
Show( "call", &cFn.( 7 ) )

FUNCTION Twice( x )
   RETURN x * 2
```

- Para renomear **cFn**, mude a declaração e as ocorrências ligadas à mesma
  variável para cFunction. O resultado inclui `&cFunction` e
  `&cFunction.( 7 )`. Preserve o ponto delimitador e a string.
- Para renomear **a função Twice**, as chamadas diretas e referências
  `@Twice()` são candidatas verificáveis no código. Aqui a string também
  serve à leitura da PRIVATE. Substituir "Twice" por "DoubleIt" em todos os
  lugares quebraria essa leitura. Separe o uso, por exemplo com
  `LOCAL cVar := "Twice", cFunc := "DoubleIt"`, ou mantenha a API antiga.
- Para renomear **a PRIVATE Twice**, a ligação depende da pilha de chamadas.
  Uma mudança no texto compartilhado pode desviar a chamada da função.
  A ferramenta deve apresentar os consumidores observados para análise.

O índice experimental separa `inputVariable` (nome e posição da variável
que fornece o valor) de `candidate` (possível nome interpretado).
A posição é relativa ao arquivo e usa bytes, com fim exclusivo. Um candidato
não é uma posição editável. A ausência de posição não autoriza busca textual.

## Como ler as tabelas

**Local** significa que a identidade da variável pode ser comparada pelo
vínculo fornecido pelo compilador. **Direto** indica uma referência escrita
no programa, a verificar no escopo e no projeto. **Dinâmico** pede análise
da origem do valor ou do receptor. **Preservar** indica uma propriedade
que a transformação deve manter. A decisão é por símbolo e operação.
Um caso pode combinar várias categorias.

### Blocos, símbolos e argumentos

Neste programa, nSeed vale 7, bCalc é um bloco que chama Twice e bMake
devolve bCalc. A função Twice dobra o argumento.

| Saída | Fonte | Resultado | O que pode mudar |
|---|---|---|---|
| literal | `Eval( {\|x\| Twice(x) }, nSeed )` | 14 | Local nSeed e parâmetro x. Twice é direto |
| stored | `Eval( bCalc, nSeed )` | 14 | Locais bCalc e nSeed. Seguir a origem do bloco |
| at-block-error | `Eval( @bCalc, 7 )` | erro 1004 | Preservar @. Referência à variável e valor do bloco têm efeitos diferentes |
| message | `bCalc:Eval(7)` | 14 | Local bCalc. A mensagem depende do receptor |
| symbol | `Eval( @Twice(), 7 )` | 14 | Referência direta de função |
| symbol-exec | `( @Twice() ):Exec(7)` | 14 | Mesma referência, mensagem Exec |
| array | `Eval( aHandlers[1], 7 )` | 14 | Local aHandlers. Seguir escritas na posição |
| hash | `Eval( hHandlers["K"], 7 )` | 14 | Local hHandlers. Preservar a chave |
| nested | `Eval( Eval(bMake), 7 )` | 14 | O primeiro Eval produz o receptor do segundo |
| capture | `Eval( {\|\| nSeed } )` | 7 | Renomear a captura junto da declaração externa |
| shadow | `Eval( {\|nSeed\| nSeed }, 5 )` | 5 | Parâmetro próprio. Preservar ao renomear o nSeed externo |
| ref, after-ref | `Eval( {\|x\| x += 2 }, @n )` | 3, n fica 3 | Preservar a escrita por referência em n, inicialmente 1 |
| missing | `Eval( {\|x,y\| ValType(y) }, 1 )` | U | Argumento ausente vira NIL |
| extra | `Eval( {\|x\| x }, 2, 3 )` | 2 | Preservar a avaliação dos argumentos extras |
| last | `Eval( {\|\| n++, n * 2 } )` | 8 | Efeito da primeira expressão e valor da última |
| forward | `Forward( bCalc, 7 )` → `Eval( b, ... )` | 14 | Preservar encaminhamento e aridade |
| aeval | `AEval( {1,2}, {\|x\| n += x } )` | n fica 7 | Callback e captura mutável |
| heval | `hb_HEval( hHandlers, {\|k,b\| ... Eval(b,7) ... } )` | K14 | Chave e valor passam por parâmetros diferentes |
| dbeval | `dbEval( {\|\| n += QA->AMOUNT } )` | n fica 48 | Local n, campo vinculado ao esquema da tabela |

### Comandos .ch e APIs C

| Saída | Fonte | Resultado | Critério |
|---|---|---|---|
| ch-direct | `RUN DIRECT Twice WITH 7` | 14 | `@<fn>()` mantém uma referência de função |
| ch-text | `RUN TEXT Twice WITH 7` | 14 | `<"fn">` transforma o argumento em texto para Do. Consultar stringifiedFrom |
| ch-block | `RUN BLOCK Twice(nSeed)` | 14 | `<{exp}>` cria um bloco. nSeed continua ligado ao local do .prg |
| c-eval | `CEvalName( "Twice", 7 )` | 14 | hb_evalNew + hb_evalPutParam + hb_evalLaunch interpretam o nome |
| c-item | `CItemName( "Twice", 7 )` | 14 | hb_itemDoC aceita o nome. Um analisador apenas de PRG não conhece esse contrato |

O teste edita o argumento nSeed no .prg sem tocar no .ch. Ao editar uma
regra do .ch, considere todos os consumidores e perfis de compilação.
Uma ocorrência em uma regra compartilhada pode gerar vínculos diferentes.

### Macros, atribuições e nomes compostos

Aqui cKey contém "value", cRoot contém "value", cSuffix contém "1",
cCode contém "Twice(7)" e cArray contém "items". Os efeitos são sequenciais.

| Saída | Fonte | Resultado | Critério |
|---|---|---|---|
| simple, dot | `&cKey`, `&cKey.` | 10, 10 | Local cKey. Dinâmico value. Preservar ponto |
| expression | `&( cCode )` | 14 | Local cCode. O texto é outra expressão |
| array-code | `&( aCodes[1] )` | 14 | Local aCodes. Rastrear o conteúdo do array |
| suffix | `&cRoot.1` | 11 | Compõe value1. O 1 é parte do nome resultante |
| prefix | `value&cSuffix` | 11 | Prefixo literal e sufixo dinâmico |
| joined | `&cRoot&cSuffix` | 11 | Duas substituições compõem um nome |
| string | `"&cRoot.1"` | value1 | Substituição textual. Com -km imprime &cRoot.1 literalmente |
| macro-index | `&cArray.[2]` | 7 | Primeiro resolve items, depois indexa |
| private | `PRIVATE &cCreate := 31` | lateVar vale 31 | Declara uma variável cujo nome vem de outra |
| public | `PUBLIC &cPub` | globalVar recebe 32 depois | Escopo público e nome dinâmico |
| write | `&cKey := 12` | 12 | Escreve em value, preserva cKey |
| compound | `&( cKey ) += 2` | 14 | Leitura e escrita no destino |
| post | `&cKey++` | value fica 15 | Atualiza o alvo indireto |
| byref | `Bump( @&cKey )` | value fica 16 | Passa referência ao alvo, não a cKey |
| memvar | `m->&cKey := 17`, `MEMVAR->&(cKey)` | 17 | Namespace explícito, nome dinâmico |
| read-name | `&cFn` | 99 | Leitura da PRIVATE Twice |
| call | `&cFn.(7)` | 14 | Chamada da função Twice |
| call-expr | `&( "Twi" + "ce" )(7)` | 14 | Expressão produz o nome da função |
| sem saída | `DO &cFn WITH 7` | retorno descartado | Procedimento por nome. Preservar regras de passagem de DO |

### Listas, objetos e áreas

Com -kx, cList contém "2,3" e cIndex contém "2,1".

| Saída | Fonte | Resultado | Critério |
|---|---|---|---|
| list | `CountArgs( &cList )` | 2 | Um token fornece dois argumentos |
| array-list | `Len( { &cList } )` | 1 | O otimizador usa o comprimento sintático |
| array-temp | `aCodes := { &cList }` depois `Len(aCodes)` | 2 | O array materializado contém dois elementos |
| array-built | `{ 0, &cList, 4 }` | tamanho 4 | Preservar expansão dentro da lista |
| paren | `( &cList )` | 3 | Valor da última expressão |
| index-list | `aGrid[ &cIndex ]` | 3 | Dois índices selecionam linha 2 e coluna 1 |
| property | `o:&cMsg := 22`, `o:&(cMsg)` | 22 | Local cMsg. Setter e getter dependem do receptor |
| with | `WITH OBJECT o` e `:&cMsg++` | 23 | Receptor implícito |
| method | `o:&cMsg.()` | 23 | Seletor GenCode resolvido em execução |
| field | `QA->&cField := 41`, `QA->&(cField)` | 41 | Nome de coluna dinâmico |
| area | `&cArea.->AMOUNT` | 41 | Área dinâmica, coluna escrita diretamente |
| both | `&cArea.->&cField` | 41 | Área e coluna dinâmicas |
| area-expr | `&(cArea)->( AMOUNT + 1 )` | 42 | Expressão avaliada no contexto da área |

O caso Len vem de hb_compExprReduceLEN em src/common/expropt2.c. A função
usa nLength e descarta o argumento. O próprio arquivo contém um FIXME.
O teste documenta o comportamento desta revisão. Extrair uma variável
temporária exige uma verificação diferente de renomear uma variável.

## Duas gramáticas e configurações

[dialect.prg](../../tests/ast/forms/dialect.prg) verifica uma diferença
entre src/compiler/harbour.y e src/macro/macro.y. Em código .prg,
`&( cFn )(7)` devolve 14. No compilador de macros,
`hb_macroBlock( '&( cName )( 7 )' )` resulta em NIL, enquanto
`hb_macroBlock( '&cName.( 7 )' )` gera um bloco que devolve 14.
A produção FunCall do compilador de macros aceita MacroVar nesse ponto.
A do compilador principal aceita MacroAny. Com -kx- o caso de lista
`Pairs( &cArgs )` gera erro 1449 em vez de produzir dois argumentos.

Veja também [dynamic.md](dynamic.md) para os testes de captura antecipada
`{|| &cExpr }` e tardia `{|| &(cExpr) }`, -kd, símbolos, função STATIC,
classe de CHARACTER, execução de texto, métodos Eval e @Eval().
As configurações de hb_SetMacro em execução também precisam ser consideradas.

## Onde investigar no repositório

| Camada | Arquivos e pontos de entrada |
|---|---|
| Pré-processamento | src/pp/ppcore.c e tests/pp.prg para marcadores e limites de tokens |
| Léxico e gramáticas | src/compiler/complex.c, src/compiler/harbour.y, src/macro/macrolex.c, src/macro/macro.y |
| Expressões | src/common/expropt1.c, include/hbexpra.c (hb_compExprNewFunCall), include/hbexprb.c (hb_compExprUseMacro, hb_compExprCodeblockPush, hb_compExprUseAliasMacro) |
| Blocos e mensagens | src/vm/evalhb.c (EVAL), src/vm/classes.c, src/vm/hvm.c (hb_vmSend, hb_vmEval), src/vm/codebloc.c |
| API C e chamadas indiretas | src/vm/eval.c, src/rtl/do.c, src/vm/dynsym.c |
| Execução de macros | src/vm/macro.c, include/hbpcode.h, src/vm/hvm.c, src/compiler/genc.c |
| Exemplos originais | doc/en/evalhb.txt, doc/en/macro.txt, tests/macro.prg, tests/omacro.prg, tests/arreval.prg, tests/dbeval.prg |

## Como reproduzir

Após compilar Harbour em Linux/GCC, execute na raiz do repositório

```sh
sh tests/ast/complex.sh
python3 -B tests/ast/index.py tests/ast/forms/forms.prg --dynamic > forms.json
```

[forms_test.py](../../tests/ast/forms_test.py) gera C com -gc2 e compara os
opcodes emitidos com todos os HB_P_MACRO* de include/hbpcode.h. Verifica
o resultado antes e depois de renomear oito locais numa cópia descartável.
Os 42 intervalos são deduplicados por origem física e vínculo. O parâmetro
nSeed sombreado e o bCalc de TryByRef permanecem intactos. As renomeações
foram escolhidas para o teste, sem colisão. O resultado não demonstra que
nomes arbitrários ou edições em outros projetos sejam seguros.
