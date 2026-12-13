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

## Regras opcionais do compilador por módulo

Esta branch acrescenta duas opções independentes. Ambas começam desligadas.
O índice experimental continua sendo uma ferramenta de leitura. A ausência
de uma prova global de segurança deixou de gerar uma recusa automática de
renomeação. A edição automática de funções públicas continua fora do escopo.

| Opção | Diagnóstico | Exceção no início do .prg |
|---|---|---|
| `-kn` | E0079 para macros e primitivas de despacho dinâmico selecionadas | `#pragma ALLOWDYNAMIC(ON)` |
| `-kp` | E0080 para criação de PRIVATE via __mvPrivate | `#pragma ALLOWPRIVATE(ON)` |

Combine as duas opções com `-knp`. Use `-kn-` ou `-kp-` para desligar
a opção correspondente na linha de comando. Consulte `harbour -k?`.
Os pragmas aceitam ON e OFF e devem preceder o primeiro token de código.
Coloque-os antes dos includes. A permissão vale para a unidade compilada e
é reiniciada ao entrar no próximo módulo, inclusive via DO outroModulo.

Um .ch pode definir um #xcommand que produz Do(). A definição sozinha
compila. Ao expandir o comando, o compilador aplica a política do .prg
consumidor. O próprio .ch não pode conceder permissão. Um pragma ativo
dessas duas famílias em um include ou após o início do código gera E0024.

### Exemplo com hbmk2

Em main.prg use

```harbour
PROCEDURE Main()
   OutStd( Invoke( "DoubleIt", 7 ), hb_eol() )
   RETURN

FUNCTION DoubleIt( n )
   RETURN n * 2
```

Em bridge.prg concentre a chamada por nome.

```harbour
#pragma ALLOWDYNAMIC(ON)
FUNCTION Invoke( cName, n )
   RETURN Do( cName, n )
```

Com o hbmk2 recompilado nesta branch, execute

```sh
hbmk2 main.prg bridge.prg -knp -gtstd -oexample
./example
```

O resultado é 14. Remover o pragma de bridge.prg gera E0079.
O texto "DoubleIt" ainda é um contrato entre módulos e precisa de revisão
quando o nome público mudar. Para restringir também os nomes aceitos, o
adaptador pode traduzir chaves externas para chamadas diretas conhecidas.

### Alcance e limites

- A flag -kn detecta a sintaxe de macro com &, substituição de macrotext
  quando o compilador a emite e chamadas diretas a hb_macroBlock,
  __dynsN2Sym, __objSendMsg, Do e hb_ExecFromArray. Nos dois últimos casos
  admite um bloco literal ou referência de função direta no primeiro
  argumento. Uma variável contendo um bloco continua sujeita à regra em
  Do e hb_ExecFromArray. A sintaxe Eval(b) continua permitida.
- O critério é sintático. Um método o:Do(c) não aciona a regra de Do(c).
  Símbolos recebidos de fora, chamadas indiretas, APIs adicionais, código
  nativo e serviços encapsulados podem escapar da lista. O pragma é uma
  convenção explícita de projeto, disponível a qualquer módulo raiz.
- A flag -kp atua na emissão de __mvPrivate. PUBLIC, PARAMETERS, leitura
  de MEMVAR e referências m->x não são alvo geral dessa opção.
- No compilador original, -w3 -es2 faz avisos impedirem a geração de código.
  No teste, uma leitura ambígua gerou W0001. PRIVATE x := 1 seguido de
  leitura m->x gerou W0002 na inicialização. PRIVATE x seguido de leitura
  m->x compilou. As opções -a e -v alteram o tratamento de memvars.
  A autorização de PRIVATE não silencia avisos existentes.

Execute `sh tests/ast/complex.sh` após compilar no Linux/GCC. A suíte
inclui o compilador de linha de comando e o embutido em hbmk2.
