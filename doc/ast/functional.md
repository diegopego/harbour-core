# Isolar classes atrás de funções

O compilador experimental oferece uma política de código-fonte independente
de `-kn` e `-kp`. A opção não altera o comportamento padrão da linguagem.

| Opção | Efeito no módulo |
|---|---|
| Sem opção, `-kf0` ou `-kf-` | Mantém o uso normal de objetos |
| `-kf1` | Emite W0036 e identifica o primeiro nível que bloquearia cada uso |
| `-kf2` | Emite E0081 para definição, associação ou alteração de classes reconhecida pelo compilador. Permite consumir objetos |
| `-kf3` ou `-kf` | Também bloqueia envio de mensagens, WITH OBJECT, QSelf() e chamadas diretas a primitivas selecionadas de manipulação de objetos |

A última seleção de nível prevalece. W0036 é visível mesmo com `-w0`.
Como outros avisos, pode impedir a geração de código com `-es2`. Em projetos
que usam essa política, faça uma auditoria separada com `-kf1 -es0`.
Essa seleção de severidade afeta todos os avisos da compilação de auditoria.

O compilador verifica os tokens e chamadas depois da expansão dos comandos.
Por exemplo, `CREATE CLASS` de hbclass.ch emite __clsLockDef mesmo quando
HB_CLS_NO_DECLARATIONS elimina _HB_CLASS. Um #xcommand pode gerar vários
avisos na mesma linha. Incluir um cabeçalho que apenas define comandos
não constitui um envio. Uma expansão que usa esses comandos é verificada
no módulo consumidor. As listas de primitivas estão em hb_compObjectCall,
em include/hbexpra.c. A política reconhece nomes, sem resolver a implementação
vinculada. Definições feitas por bibliotecas externas ou mecanismos próprios
podem escapar da lista.

## Aplicação e biblioteca

A partir da raiz de uma árvore compilada em Linux/GCC, com harbour e hbmk2
desta branch no PATH, execute em um diretório temporário

```sh
src="$PWD"
(
   set -eu
   tmp=$(mktemp -d)
   trap 'rm -rf "$tmp"' EXIT
   cd "$tmp"
   hbmk2 "$src/tests/money.prg" -hblib -dMain=MoneyDemo -ocash
   hbmk2 "$src/tests/ast/functional/main.prg" "$src/tests/ast/functional/adapter.prg" libcash.a -kf3 -kn2 -kp -w3 -es2 -gtstd -oclient
   ./client
)
```

A biblioteca Money permanece no modo padrão. A definição de Main no build
evita conflito com a entrada da aplicação. A fachada recebe dois números e
devolve 440 centavos para os valores de exemplo. Apenas adapter.prg usa
`#pragma ALLOWOBJECTS( ON )` antes do primeiro token de código. A permissão
é local ao módulo, não pode ser concedida por um include e não libera Eval
nem PRIVATE. O inventário com `functional=True` exige -kf3 e classifica
a fachada como manual. O inventário padrão permanece disponível a projetos
que utilizam classes.

## Limite verificado

Em wrapper.prg uma função devolve o próprio Money. Em leak.prg, mesmo com
-kf3 -kn2 -kp, o valor passa por um array e um hash. Uma atribuição e
uma soma invocam os operadores da classe. O teste observa O O. Não há
garantia de pureza, ausência de objetos ou tipo de retorno. Uma função
com nome Money() e uma soma entre variáveis são válidas em código comum.
Proibir essas formas prejudicaria também os projetos procedurais.
A verificação de retorno e de elementos de coleções exige análise de tipos.

## Regressão

Execute `sh tests/ast/complex.sh` e `sh tests/ast/real_projects.sh > projects.json`.
O segundo exercício classifica cada PRG isolado e compara o HRB em auditoria
com o normal. Na amostra Linux/GCC, 54 dos 108 módulos passaram em -kf2
e 37 em -kf3. Os 53 módulos com _HB_CLASS foram identificados. O módulo
adicional bloqueado em -kf2 foi contrib/xhb/cstruct.prg, que registra classes
e mensagens com __clsNew e __clsAddMsg. Os projetos foram escolhidos por
usarem classes. Os números não representam a comunidade.
