# Chamadas dinâmicas e impacto de uma renomeação

Após compilar o Harbour com hbmk2 em Linux/GCC, na raiz do projeto execute

```sh
python3 -B tests/ast/index.py tests/ast/dynamic/dispatch.prg --dynamic > dispatch.json
sh tests/ast/complex.sh
```

O índice lê uma unidade de compilação com seus includes ativos. Use
`-I pasta` e `-D NOME` para selecionar outra configuração. A suíte executa
programas de teste controlados. O índice apenas compila o módulo e os
fragmentos de macro identificados. A opção não edita arquivos.

## O que a VM executou

No teste, DynPrice multiplica por 2 e DynOther por 3. Resultados do build
padrão com a função pública e o argumento 7.

| Expressão | Resultado |
|---|---|
| `Eval( "DynPrice", 7 )` ou `Eval( "DynPrice(7)" )` | erro 1004 |
| `Eval( __dynsN2Sym( "DynPrice" ), 7 )` | 14 |
| `__dynsN2Sym( "DynPrice" ):Exec( 7 )` | 14 |
| `Do( "DynPrice", 7 )` | 14 |
| `Do( "DynPrice(7)" )` | erro 1001 |
| `hb_ExecFromArray( { "DynPrice", 7 } )` | 14 |
| `&( "DynPrice(7)" )` | 14 |
| `Eval( hb_macroBlock( "DynPrice(7)" ) )` | 14 |
| `Eval( hb_macroBlock( "{\|x\| DynPrice(x)}" ) )` | outro bloco, que recebe 7 no segundo Eval |
| `Eval( oRunner, 7 )` | 28 pelo método Eval da classe |

O compilador pode transformar Eval em envio de mensagem
(`include/hbexpra.c`). Por isso ler só a implementação de EVAL em
`src/vm/evalhb.c` perde casos importantes. Consulte também
`src/vm/dynsym.c` para __dynsN2Sym, `src/vm/classes.c` para símbolos e
__objSendMsg, `src/rtl/do.c` para Do e `src/vm/eval.c` para hb_ExecFromArray.

Em binding.prg, a PRIVATE cExpr muda de "DynPrice(7)" para "DynOther(7)"
depois de criar os blocos e antes de avaliá-los.

| Construção | Resultado posterior |
|---|---|
| `{\|\| &cExpr }` | 14 |
| `{\|\| &( cExpr ) }` | 21 |
| `hb_macroBlock( cExpr )` | 14 |
| `&( "{\|\| " + cExpr + " }" )` | 14 |

A forma da macro e o momento de construção importam. Veja
`include/hbexprb.c`. Em local.prg a forma com &cName. no bloco e LOCAL
produziu E0047 no padrão. Com -kd compilou e devolveu 14.
A opção -kd é testada diretamente no hbmk2, fora do índice.

## Teste de quebra

Em uma cópia temporária, a suíte renomeia a declaração e a chamada direta
dentro do bloco literal. O executável compila e o bloco literal devolve 14.
Com a entrada externa DynPrice, 12 chamadas antes válidas falham, dez com
1001 e duas com 1004. Tornar a função STATIC reproduz a mesma quebra.
O bloco que fabrica outro bloco ainda devolve um bloco. O erro aparece
ao executar o bloco interno.

Outra cópia ajusta manualmente também as strings, a concatenação, o comando
e o #define do .ch. Todos os resultados originais voltam com a entrada
NewPrice. Com a entrada antiga só a chamada externa falha. Uma migração
real exige verificar os produtores desses dados ou preservar um ponto
de entrada compatível.

## Como interpretar dynamic.sites

- O índice registra candidatos lexicais, inclusive nomes concatenados e
  texto de variáveis simples. Em SHOW NAMED, source aponta para Do no
  .ch e stringifiedFrom aponta para o argumento físico no .prg.
- symbol-lookup registra a conversão de nome em símbolo. Um símbolo pode
  ser armazenado sem jamais ser chamado. Métodos dependem do receptor.
- A sonda instrumenta hb_macroGenPushSymbol e hb_macroGenMessage em
  src/vm/macro.c somente com HB_MACRO_INDEX_TEST. Ela usa hb_macroBlock
  sem avaliar o resultado. Aceita texto ASCII de até 32768 caracteres,
  sem NUL. Os símbolos vêm da geração de código e podem incluir chamadas
  condicionais. Uma compilação bem-sucedida não garante resolução na VM.
- atScan reflete o texto observado na travessia. O destino posterior
  pode mudar. O índice não modela todo o fluxo, efeitos de chamadas,
  aliases, macros recursivas, classes escalares ou todas as opções da VM.
  Valores externos e parâmetros sem valor conhecido ficam pendentes.
- complete permanece falso. review-required sinaliza revisão ao consumidor
  do JSON. not-assessed também não autoriza edição. O protótipo não possui
  renomeação automática de funções públicas nem prova ausência de referências.
