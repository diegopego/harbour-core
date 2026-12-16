# Contratos experimentais de retorno primitivo

O experimento usa a sintaxe que o parser do Harbour já aceita. Inclua
a assinatura no módulo que implementa a função, antes da definição.
Uma declaração visível apenas no consumidor não instrumenta uma biblioteca
já compilada.

```harbour
// amounts.ch
DECLARE Amount( nMode AS NUMERIC ) AS NUMERIC
```

```harbour
// adapter.prg
#pragma ALLOWOBJECTS( ON )
#include "amounts.ch"

FUNCTION Amount( nMode )
   LOCAL m := Money():new( 1 )
   IF nMode == 0
      RETURN m:nValue
   ENDIF
   RETURN m
```

| Opção | Comportamento |
|---|---|
| Sem opção, `-kt0` ou `-kt-` | Mantém o comportamento anterior |
| `-kt1` | W0037 em retorno vazio ou de tipo evidentemente incompatível. Não instrumenta o código gerado |
| `-kt2` ou `-kt` | E0082 nos mesmos casos. Confere na execução os retornos de tipo não determinado |

A última seleção prevalece. W0037 segue -es e aparece mesmo com -w0.
Use -es0 em uma compilação de auditoria se o build transforma avisos em
falhas. A auditoria não informa todas as violações que dependem dos dados.

## Alcance e execução

São reconhecidos NUMERIC, CHARACTER, LOGICAL e DATE. A declaração deve
sobreviver ao pré-processamento. Verifique o .ppo se um cabeçalho remove
DECLARE, como pode acontecer com HB_CLS_NO_DECLARATIONS. O compilador
captura a assinatura no início da função. O teste não exige declaração
de toda função, nem valida parâmetros, classes, elementos de coleções,
NIL opcional ou implementações externas. A política -kf não é alterada.
Quando a fachada precisa manipular objetos, ALLOWOBJECTS não desativa -kt.

O compilador verifica literais, blocos, arrays e hashes identificáveis.
Uma variável ou chamada de tipo incerto é avaliada uma única vez.
O resultado passa por __HBRETCHECK, em src/rtl/valtype.c, antes de sair da
função. A validação não converte o valor. Uma incompatibilidade gera
EG_DATATYPE com subcódigo experimental 3098, nome da função e tipo recebido.
O caminho implícito de saída sem valor também é verificado quando atingido.
Código gerado que usa o auxiliar requer a RTL desta branch. Para um HRB,
o programa hospedeiro precisa disponibilizar o símbolo. Não há opcode novo.

## Reprodução

Após o build Linux/GCC, execute na raiz

```sh
sh tests/ast/complex.sh
```

O teste tests/ast/return_test.py compila a biblioteca Money separadamente
e executa o consumidor com -kt2 -kf3 -kn2 -kp. O caso válido devolve 440.
Os caminhos negativos testam um objeto direto, um objeto retirado de um
array dentro de um hash, atribuição sobrecarregada, texto, NIL, três outros
tipos incompatíveis e saída implícita. O W0007 de FallThrough com -w3
é intencional. O contador por referência testa avaliação única.

Ainda falta inferência de fluxo. Por exemplo, a chamada Money():new( 1 )
não prova por si só o tipo retornado. Uma futura otimização que elimine
a checagem precisa levar em conta sobrecargas de operadores e aliases.
