# AST experimental do Harbour

A saída de index.py contém ast, a árvore do módulo após o pré-processamento, e events, as decisões de escopo do compilador. O campo incomplete permanece verdadeiro. Use o índice para investigação e testes. Ele ainda não permite autorizar automaticamente uma refatoração de projeto.

## Como reproduzir

Na raiz da revisão c3ab0b9 do fork, aplique o patch acumulado em uma branch nova. Pule o git am se os cinco commits já estiverem presentes. O teste foi realizado em Linux x86_64 com GCC e Python 3.12.

```sh
git am /caminho/harbour-ast-005.patch
HB_BUILD_CONTRIBS=no HB_BUILD_DOC=no make -j6
python3 -B tests/ast/index.py tests/ast/branches/flow.prg > flow.json
python3 -B tests/ast/index.py tests/ast/complex/main.prg -D AUDIT -D IMPLICIT_READ > main.json
python3 -B tests/ast/index.py tests/ast/classes/reader.prg > reader.json
tests/ast/complex.sh
tests/ast/check.sh
bin/linux/gcc/hbtest
```

Os JSONs podem ser reabertos quando o compilador já terminou. O script aceita um PRG por vez e recompila o executável experimental em diretório temporário. Para opções e significado dos eventos, consulte [origins.md](origins.md).

## Exemplo de leitura de flow.json

Em ast.children[0].body, procure o nó Sequence. O primeiro item de seu corpo é um ForEach. Dentro dele há um If com três ramos. A chamada do primeiro ramo veio do comando TESTE em flow.ch.

- O nome OUTSTD tem origem no cabeçalho. A chamada aninhada a EVAL sobrevive na árvore.
- O argumento nItem aponta para a ocorrência em flow.prg. A string produzida por <"v"> tem stringifiedFrom apontando para os mesmos bytes. Essa dependência sinaliza que renomear a variável pode mudar texto observável.
- O primeiro elemento do array dentro do hash ainda contém a soma e a multiplicação. A execução imprime 28 nItem na primeira linha, seguida de zero, stop e done.
- O bloco de recuperação registra o alvo oError. A árvore preserva os corpos de RECOVER e ALWAYS separadamente.

source e stringifiedFrom usam intervalos de bytes a partir de zero com fim exclusivo. O segundo representa uma dependência indireta e não deve ser usado para editar um literal. A transformação é registrada apenas para o marcador padrão de conversão de um único identificador em uma string.

## Como a árvore é produzida

O script parser_probe.py instrumenta uma cópia temporária do parser distribuído em src/compiler/harbour.yyc. Cada deslocamento copia o valor do token. Cada redução registra o símbolo à esquerda da produção e a quantidade de componentes à direita, antes que a ação semântica possa substituir ou liberar expressões. O script verifica os pontos de inserção e interrompe a construção se o esqueleto gerado mudar. Não há uma gramática paralela.

syntax_tree.py consome esses eventos em uma segunda pilha, remove pontuação e ações intermediárias e constrói nós de rotinas, expressões, comandos e estruturas de controle. A árvore nasce em Python a partir do registro do parser. A API C do compilador convencional não mantém a árvore em memória. As produções sem tratamento específico podem aparecer com o nome da gramática e children. O leitor exige aceitação e uma pilha final consistente.

## Verificação e limites

trees.py grava e relê os JSONs, verifica a estrutura de exemplos dirigidos, executa flow.prg e compara os HRBs emitidos com e sem instrumentação. Também analisa os 13 PRGs de utils/hbtest e compara seus HRBs. Esses testes não demonstram cobertura de todas as produções.

O modelo representa o programa expandido em uma configuração. Métodos gerados por hbclass.ch aparecem como rotinas expandidas. Não há representação completa de classes originais, comentários, diretivas inativas ou histórico de regras. Apenas alguns identificadores têm intervalos verificados. Literais conservam valores interpretados, com bytesHex para sequências inválidas em UTF-8. A saída não reproduz a grafia integral do fonte. O volume de eventos e a profundidade da serialização JSON ainda limitam módulos muito grandes. Uma mudança de versão de Bison ou do parser distribuído requer nova validação.
