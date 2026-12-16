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
| Sem opção, `-kn0` ou `-kn-` | Permite código dinâmico sem diagnóstico dessa política | Dispensável |
| `-kn1` | W0035 para preparar a migração, inclusive com `-w0` | `#pragma ALLOWDYNAMIC(ON)` |
| `-kn2` ou `-kn` | E0079 para macros e primitivas de despacho dinâmico selecionadas | `#pragma ALLOWDYNAMIC(ON)` |
| `-kp` | E0080 para criação de PRIVATE via __mvPrivate | `#pragma ALLOWPRIVATE(ON)` |

Use `-kn1` para inventariar os mesmos usos que `-kn2` bloqueia.
O aviso segue a política geral do Harbour. Com `-es0` o compilador gera
a saída e retorna sucesso. Com `-es1` gera a saída e retorna falha.
Com `-es2` retorna falha sem gerar a saída. Se o projeto exige `-es2`,
rode uma compilação de auditoria separada com `-kn1 -es0`. Essa alteração
de severidade afeta todos os avisos daquela compilação. O refatorador
continua exigindo o nível de bloqueio para seu inventário.

A última seleção de nível prevalece. A restrição de PRIVATE é independente.
Use `-kn1p` para avisar sobre despacho e bloquear PRIVATE.
Combine as duas opções de bloqueio com `-knp`. Use `-kn-` ou `-kp-` para desligar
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

- A flag -kn exige isolamento de Eval, :Eval e :Exec mesmo quando o
  argumento é um bloco literal ou referência de função direta. Também
  restringe AEval, dbEval, hb_HEval, hb_waEval, hb_MLEval, hb_mutexEval,
  hb_execMsg, hb_forNext, Do e hb_ExecFromArray, sem inferir o receptor.
  Continua detectando a sintaxe de macro com &, a emissão de macrotext,
  hb_macroBlock, __dynsN2Sym, __objSendMsg e as funções de compilação.
  A lista de funções está em hb_compDynamicCall, em include/hbexpra.c.
  As mensagens são identificadas após o pré-processamento em complex.c.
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

## Investigação complementar de Eval e caminhos indiretos

### A origem do receptor

Em tests/ast/dynamic/consumer.prg a mesma linha `Eval( x, 7 )` recebe
quatro tipos de entrada. O módulo origin.prg concentra as operações com
texto e declara ALLOWDYNAMIC. Este teste de semântica usa o compilador padrão. Com -kn, o consumidor também precisa isolar Eval.

| Entrada | Observação reproduzida |
|---|---|
| Bloco literal com captura de n | 14 e depois 21 quando n muda de 2 para 3 |
| Bloco criado por hb_macroBlock em outro módulo | 14 |
| Símbolo criado por __dynsN2Sym em outro módulo | 14 |
| "DoubleIt" após associar uma classe ao tipo CHARACTER | 14 |

Uma captura mutável pode alterar o resultado sem alterar a identidade da
variável capturada. O segundo bloco tem origem textual, embora ambos tenham
ValType igual a B. Só a inspeção de quem construiu o bloco distingue os casos.

O programa instala um método Eval na classe de CHARACTER que chama
`Do( Self, n )`. A classe define o significado da string. Na configuração
padrão, tanto o nome quanto a expressão textual passaram por erro 1004.
A implementação de EVAL em src/vm/evalhb.c exige bloco. A transformação
em include/hbexpra.c permite o envio de mensagem em src/vm/classes.c.
Com a classe instalada, `Eval( "DoubleIt", 7 )` retornou 14 e
`Eval( @Eval(), "DoubleIt", 7 )` chamou a função por referência e deu 1004.

### Regras adicionais de -kn

| Forma | Tratamento |
|---|---|
| Type(expressão) | E0079, exceto literal simples como "x", "m->x" ou "db->x" |
| hb_threadStart | Requer módulo manual, inclusive com bloco literal |
| hb_inetPeriodCallback | Permite consulta de um argumento. Registro exige módulo manual |
| hb_hrbRun, hb_hrbLoad, hb_hrbDo, hb_hrbGetFunSym | E0079 para execução, carga e resolução de função em HRB |
| hb_libLoad, hb_libGetFunSym, hb_dynCall | E0079 para carga e chamadas externas |
| __dbgSendMsg | E0079 para envio de mensagem pelo depurador |

A regra atua na construção da chamada antes da otimização. Abrange também
referências como `@Do()`. A flag -kp cobre agora `@__mvPrivate()`.
O teste policy.py verifica diagnósticos de compilação e exceções. Os casos
de biblioteca nativa e callback de rede são testados sem carregar bibliotecas
externas nem abrir conexões.

Em indirect.prg, `Type( "Eval(b)" )` retornou N e incrementou o contador
uma vez. Já `Type( "DoubleIt(7)" )` retornou UI sem incrementá-lo. A VM
pode avaliar código ao determinar o tipo de uma expressão e trata funções
de usuário de modo especial (src/rtl/type.c e src/vm/macro.c). Em início
de comando, o mesmo texto pode virar __TypeFile pelo include/std.ch.
O teste usa o resultado do pré-processador para distinguir os casos.

No build multithread, hb_threadStart com atributo 0 e nome textual retornou
14 via hb_threadJoin. Um módulo compilado de texto por hb_compileFromBuf
e executado por hb_hrbRun também retornou 14. Esses testes executam apenas
programas controlados. O índice não chama Type sobre texto do usuário.

### Riscos que permanecem para refatoração

1. Um módulo autorizado pode receber um nome ou devolver um símbolo ou
   bloco. A chamada no consumidor não revela a origem. Bancos de dados,
   parâmetros externos e código de terceiros podem guardar nomes antigos.
2. A classe do receptor pode variar, inclusive para escalares. Métodos
   Eval, Exec, mensagens resolvidas em execução e mudanças na hierarquia
   podem redirecionar a chamada. Símbolos e blocos também podem chegar a
   callbacks como AEval, sem um Eval explícito no consumidor.
3. A regra por primitiva não examina todo o código da RTL. src/rdd/dbtotal.prg,
   src/rtl/achoice.prg, src/rtl/dbedit.prg e src/rtl/treport.prg contêm
   conversões de texto em bloco. Índices e filtros podem usar expressões
   compiladas pelo RDD. Esses caminhos foram identificados por leitura.
4. Em implicit.prg, com -knp -w3 -es2, tanto a atribuição a m->FreshName
   quanto __mvPut criaram variáveis de escopo 2 (HB_MV_PRIVATE_GLOBAL,
   include/hbmemvar.ch). A presença de uma memvar anterior pode mudar o
   efeito da escrita. -kp não proíbe todas as escritas em memvars.
5. Strings de reflexão como hb_IsFunction, __objHasMsg e referências
   simples de Type podem mudar de significado sem executar uma função.
   Uma renomeação pode afetar também o destino que já usa o nome novo.
6. Um .ch pode transformar um identificador em texto ou mudar o vínculo
   conforme o perfil de compilação. É preciso revisar consumidores e
   configurações. A origem do token permite apontar o argumento correto.

Há falsos positivos possíveis com blocos passados em variáveis, atributos
calculados de threads, expressões de Type apenas consultivas e funções
homônimas. As regras são opcionais. O índice registra indícios sem
autorizar alterações nem vetar o projeto inteiro.
