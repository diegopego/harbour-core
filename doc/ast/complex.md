# Refatoração através de cabeçalhos compartilhados

O teste usa dois módulos, main.prg e other.prg. Ambos incluem rules.ch, que inclui emit.ch. As edições ocorrem apenas em cópias temporárias. O programa normal não expõe uma nova opção de compilação.

## Reprodução

Em Linux x86_64 com GCC, Python 3.8 ou posterior e uma árvore limpa do Harbour com os dois commits aplicados, execute na raiz do projeto.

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

Próximo critério de integração — obter da resolução de símbolos do compilador a identidade usada dentro de cada codeblock e distinguir a captura local da resolução dinâmica sem consultar a estrutura conhecida do exemplo.
