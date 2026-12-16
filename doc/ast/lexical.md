# Compatibilidade léxica de campos

Experimento 22, Linux/GCC. Na raiz do checkout com a build desta branch no PATH,
execute `python3 -B tests/ast/lexical/check.py`. O programa imprime o inventário,
compila dois módulos em diretório temporário com -gc0 e -gc3, executa ambos e
confere dez expansões .ppo, inclusive falhas esperadas. Os números de erro
descrevem a build testada. Não há alterações na VM, no compilador ou em std.ch.

## O que está ocupado

- [ppcore.c](../../src/pp/ppcore.c) contém 46 entradas textuais em s_operators,
  incluindo a entrada condicional de reticências. O comentário sobre caracteres
  fora da tabela não garante disponibilidade. Em [std.ch](../../include/std.ch)
  ? e ?? já viram QOut e QQOut. Aspas e crase participam de literais.
- [complex.c](../../src/compiler/complex.c) tem 53 entradas em s_keytable.
  A tabela inclui comprimentos de abreviação. Não representa palavras
  universalmente reservadas. RECORD, LET, PURE, IN, MUT, INOUT, MOVE, FROZEN,
  REQUIRE e ENSURE funcionaram como locais no programa testado. IN também
  participa de FOR EACH nesse mesmo módulo. RECORD é cláusula de comandos
  de banco em std.ch. IN também aparece em regras de hbclass.ch.
- [harbour.y](../../src/compiler/harbour.y) aceita SendId literal ou macro,
  inclusive com receptor implícito em WITH OBJECT. Acesso por :: envolve
  reconhecimento de SELF em complex.c. A tradução genérica de :Preco
  captura até o objeto de classe. Veja o caso colon no teste.
- [macrolex.c](../../src/macro/macrolex.c) e [macro.y](../../src/macro/macro.y)
  processam expressões em execução. Uma string não recebe automaticamente
  as traduções do .ch no ponto de uso. O teste usa PRIVATE para disponibilizar
  os mesmos receptores ao compilador de macros. Indexação e mensagem válida
  são controles positivos. A mensagem no array comum falhou com 1004,
  enquanto o ponto e ~> falharam com 1449. O ponto também inicia .5 e
  operadores como .AND. e participa de DO <proc>.prg em std.ch.

O levantamento textual do checkout antes das novas amostras abrangeu 152 .ch
e 1074 .prg rastreados, com 1353 inícios de regras command/translate e suas
variantes x nos cabeçalhos. Nenhuma ocorrência literal de ~> ou diretiva
pragma operator no padrão procurado. A busca não resolve comentários,
condicionais, abreviações, regras produzidas em execução ou bibliotecas
externas. As contagens de tabelas consideram o fonte C antes da compilação.

## Limites de #pragma operator

Em hb_pp_pragmaOperatorNew o primeiro grupo contíguo define o operador e
o segundo, opcional, fornece a substituição. O reconhecimento consulta os
operadores do usuário antes dos estáticos e usa a primeira correspondência.
Declarar ~> como + antes de ~>> como - produz 3+>2 para 3~>>2. Inverter as
declarações produz 3-2. A ordem dos includes pode portanto importar.

O pragma isolado para ~> não cria uma produção da gramática. Com a regra de
[fields.ch](../../tests/ast/lexical/fields.ch) o acesso funciona e também
permite atribuição. Sem o pragma, a regra sozinha aceita até ~ > separado.
O teste verifica que o texto entre aspas permanece intacto.

## Decisão para o próximo exercício

Usar [prices.prg](../../tests/ast/lexical/prices.prg) e
[prices.ch](../../tests/ast/lexical/prices.ch) como referência de comparação.
O produto tem preço 18 na primeira posição. O serviço tem código 99 e preço
88 na segunda. A regra genérica devolveu 18 e 99 sem erro. Os acessores
devolveram 18 e 88. A função ainda aceita um array incompatível.

Priorizar a identidade dos símbolos. Ao renomear PROD_PRECO, seguir a
definição no .ch e seus usos, inclusive no resultado da regra em fields.ch.
Preservar SERV_PRECO, a mensagem Preco da classe, strings e índices literais.
Verificar a expansão nos dois módulos e executar os testes antes e depois.
Tratar a macro como fronteira dinâmica. Acesso por função não garante
validade do argumento, imutabilidade ou ausência de efeitos.
