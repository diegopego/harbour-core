# Refatoração através de cabeçalhos compartilhados

O teste usa dois módulos, main.prg e other.prg. Ambos incluem rules.ch, que inclui emit.ch. As edições ocorrem apenas em cópias temporárias. O programa normal não expõe uma nova opção de compilação.

## Reprodução

Em Linux x86_64 com GCC, Python 3.8 ou posterior e uma árvore limpa do Harbour com o patch acumulado aplicado, execute na raiz do projeto.

```sh
HB_BUILD_CONTRIBS=no HB_BUILD_DOC=no make -j6
tests/ast/complex.sh
tests/ast/check.sh
bin/linux/gcc/hbtest
```

O primeiro script compila uma versão isolada de ppcore.c com HB_PP_ORIGIN_TEST. Essa definição altera o tamanho das estruturas internas. Use apenas no executável de teste e nunca misture tokens de builds distintos. A versão normal de harbour e hbmk2 compila e executa os programas de teste. O programa em Python não aceita projetos externos.

## Decisões que o teste exige

| Configuração | Efeito de renomear a local cNome para cCliente em RunFirst |
|---|---|
| Padrão | Mesma saída observada |
| AUDIT | O rótulo passa de cNoMe para cCliente |
| IMPLICIT_READ | O codeblock introduzido pelo cabeçalho passa de first para dynamic |
| Ambas | Os dois efeitos ocorrem |
| OTHER_AUDIT | Apenas o outro módulo transforma o nome em texto. A saída permanece igual |

Uma ferramenta que cubra os cinco perfis deve recusar essa edição automática. Alterar também o cNome literal em LEIA NOME restaura o resultado de RunFirst, mas muda o de Other de second para wrong. As duas variáveis PRIVATE em Main tornam a troca de escopo observável sem interromper o programa. A expansão dinâmica de &cKey e o acesso M->cNome permanecem independentes da local.

O teste força essas edições em cópias descartáveis e compara a saída real com o resultado previsto. Os dois experimentos positivos são independentes.

1. Renomear EmitValue para WriteReport altera a declaração e os dois ramos do cabeçalho emit.ch. As chamadas introduzidas nos dois módulos são verificadas novamente.
2. Renomear REGISTRE para ANOTE e HB_EMIT para LOG_ENTRY exige seis edições. São duas invocações nos PRG, a definição e a chamada intermediária em rules.ch e duas definições condicionais em emit.ch. A regra homônima REGISTRE INICIO não muda. O teste confere novamente as regras escolhidas e a saída nas cinco configurações.

## Evidência e limites

Cada identificador lido recebe um número local à unidade de pré-processamento. Uma cópia de token conserva esse número. Antes de liberar a entrada, hb_pp_patternReplace informa a ligação entre o primeiro token da regra escolhida e o da invocação. O observador de marcadores assinala capturas transformadas. O teste reconstrói intervalos por arquivo, linha e coluna em bytes, confere a grafia dos identificadores e elimina edições duplicadas.

O teste conhece a forma das declarações e das regras do exemplo. O rastreamento ainda não resolve escopos arbitrários, macros em geral, abreviações, regras padrão pré-compiladas, diretivas de linha, BOM ou tokens compostos. O número da linha vem do pré-processador. O exemplo usa arquivos ASCII com LF. A saída idêntica para estas entradas não prova equivalência geral.

## Resolução de locais e capturas pelo compilador

O script complex.sh também compila um executável separado com HB_COMP_BINDING_TEST. Em hb_compVariableFind, o observador guarda a linha e a posição da local antes que o Harbour crie a cópia capturada. A cópia pode ter a linha do uso e uma posição negativa relativa ao bloco. Uma nova busca apenas para diagnóstico teria efeitos colaterais, pois hb_compVariableGet marca a variável como usada.

A chave usada nos testes combina módulo, rotina, linha da declaração e posição original. Uma leitura de escopo zero significa que a busca não achou uma declaração estática. O valor efetivo da PRIVATE foi verificado pela execução dos exemplos. O compilador sozinho não determina esse valor.

A associação entre intervalo físico e decisão semântica é experimental. Em uma cópia descartável, bindings.py substitui um candidato de cada vez por um nome de prova e recompila. A mudança de nome identifica os eventos correspondentes no fluxo original. O escopo é sempre lido do original. O teste rejeita mudanças de quantidade, rotina ou linha dos eventos e verifica a cobertura das referências esperadas. O custo é uma compilação adicional por candidato. A ordem de eventos ainda não é uma identidade persistente. Não usar este método para editar projetos externos.

## Herança e comandos com hbclass.ch

O caso classes/reader.prg compila com os cabeçalhos hbclass.ch e hboo.ch do próprio repositório. O cabeçalho reader.ch introduz um codeblock que lê cNome sem receber essa variável como argumento. A mesma posição física no cabeçalho faz referência a duas locais distintas, uma em cada método. Ambas usam a posição 2 em suas rotinas. O campo ::cNome e o parâmetro homônimo de outro bloco têm significados próprios.

| Experimento | Efeito verificado |
|---|---|
| Mudar apenas a local e seu argumento explícito no método filho | A última linha passa de child field para dynamic field |
| Tornar o argumento do comando explícito em ambos os métodos | A saída original é preservada |
| Renomear a local do filho após explicitar o argumento | Três edições no PRG. Saída idêntica, inclusive a chamada ao pai e o parâmetro de bloco |

A conversão do comando é um controle positivo escrito para o exemplo. O teste ainda não sintetiza essa correção automaticamente. Os testes comparam o HRB emitido pelos compiladores normal e instrumentado nas verificações de referência e depois das alterações selecionadas. A opção de teste não fica ativa no compilador normal.

O próximo passo é transportar a identidade de origem até os nós de expressão para substituir as recompilações de diagnóstico. Ainda falta tratar métodos e propriedades como alvos de renomeação, além de distinguir parâmetros de blocos individuais.
