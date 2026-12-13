# Índice experimental de variáveis em PRG e CH

O índice registra declarações e consultas do compilador com os intervalos dos identificadores originais. A unidade de análise é um PRG com seus cabeçalhos e suas opções de compilação. Um cabeçalho compartilhado pode ter significados diferentes em cada unidade. O JSON reúne os eventos de compilação e uma [AST experimental](tree.md) do código expandido.

## Reprodução

Na raiz de uma árvore limpa em Linux x86_64 com GCC, GNU Make e Python 3.8 ou posterior, execute os comandos abaixo. Use apenas fontes de confiança. A geração do índice compila o módulo sem executar o programa resultante. Os testes de integração executam exemplos próprios em cópias temporárias.

```sh
HB_BUILD_CONTRIBS=no HB_BUILD_DOC=no make -j6
python3 -B tests/ast/index.py tests/ast/complex/main.prg -D IMPLICIT_READ -D AUDIT > main.json
python3 -B tests/ast/index.py tests/ast/classes/reader.prg > reader.json
tests/ast/complex.sh
tests/ast/check.sh
bin/linux/gcc/hbtest
```

Para um projeto externo, informe o arquivo PRG, use -I para cada diretório adicional de cabeçalhos e -D para cada definição. O script executa o compilador no diretório do módulo. Ele monta o executável de diagnóstico em uma pasta temporária a cada invocação e direciona o HRB para essa pasta. O script não lê as opções de um HBP. A compilação usa -n e -w0.

## Como interpretar o resultado

| Campo | Interpretação |
|---|---|
| kind | decl é declaração, bind é consulta de símbolo, fold registra um uso incorporado pela otimização de atribuição |
| routine e line | Rotina e linha lógica vistas no momento da resolução |
| scope | Valor HB_VS_* de hbcomp.h. 1 representa uma local capturada, 2 uma local ou parâmetro, 0 uma busca sem declaração estática |
| slot | Posição usada na operação. Pode ser negativa em capturas |
| declarationLine e ownerSlot | Linha e posição originais da local na rotina que a declara, quando disponíveis |
| source | Caminho relativo ao módulo, início inclusivo e fim exclusivo em bytes a partir de zero. O valor null indica ausência de uma origem verificada |

Uma declaração inicializada pode produzir dois eventos na mesma posição. Um argumento expandido em dois lugares também pode aparecer duas vezes. Antes de editar, verifique todos os consumidores do intervalo e seus símbolos. O índice marca incomplete como verdadeiro porque uma consulta desconhecida ou uma expressão removida pode ficar fora da lista.

No exemplo main.prg, o intervalo [253, 258) alimenta uma captura e uma leitura direta. A leitura gerada por LEIA NOME aponta para [250, 255) em emit.ch, apesar de a linha lógica pertencer ao PRG. A grafia original deve coincidir com o nome resolvido após a conversão para maiúsculas.

## Caminho dentro do compilador

1. O pré-processador associa um identificador numérico ao token físico. As cópias mantêm esse número. Em uma macro simples como &cKey. o intervalo exclui os delimitadores.
2. O lexer transporta o número no valor semântico de cada ocorrência. A pilha do parser preserva as ocorrências enquanto lê tokens posteriores.
3. As ações da gramática registram declarações e associam a origem a HB_EXPR. A conversão de nValue := nValue + 2 para atribuição composta guarda a posição da leitura antes de liberar o nó.
4. A geração de código identifica a expressão ativa durante a consulta a hb_compVariableFind. O observador reutiliza a decisão do compilador sem provocar uma segunda busca.
5. O leitor valida os bytes de origem e agrupa as ocorrências. A análise de um módulo não depende da quantidade de substituições possíveis. Os testes ainda recompilam para comparar HRBs e verificar o comportamento depois de edições deliberadas.

## Verificação e limites

O caso positions.prg cobre 11 posições distintas, incluindo uma local sem inicializador, passagem por referência, parâmetro homônimo em outra rotina, três leituras numa mesma linha e a atribuição otimizada. Depois da renomeação em uma cópia, a saída continua sendo 9 9 9 live.

As opções HB_COMP_BINDING_TEST e HB_PP_ORIGIN_TEST mudam estruturas internas. Use o script build-probe.sh para compilar as unidades correspondentes em conjunto. O build normal usa os layouts originais. A gramática e as cópias distribuídas harbour.yyc e harbour.yyh foram atualizadas em conjunto. O ambiente de teste não tinha Bison para validar a regeneração automática.

O índice não resolve o destino dinâmico de macros, mensagens de objetos, aliases, todas as otimizações ou código inativo. A posição do identificador em &cKey. identifica a variável que contém o texto. O valor desse texto pode nomear outro símbolo. Nomes sintetizados podem não ter intervalo. Diretivas de linha, BOM, codificações legadas e nomes compostos exigem validação adicional. Não aplique alterações automáticas usando somente este índice.
