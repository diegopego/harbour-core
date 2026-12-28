# Evidência e escolhas do laboratório

## Produtores

- `src/compiler/complex.c` tokeniza as grafias de tipo em contexto.
  `src/compiler/harbour.y:327` define cabeçalhos e parâmetros. `StrongType`
  inclui numérico, caractere, data, lógico, bloco, objeto, classe, variante
  e arrays. Seguir o caminho oficial de aliases requer o lexer e o PP.
- `harbour.y:1226` registra declarações separadas e membros. `FormalList`
  e `OptList` registram formas por referência e opcionais. Em
  `include/hbcompdf.h:75`, `HB_HDECLARED` conserva retorno, classes e
  vetor de parâmetros. Em `src/compiler/hbmain.c:452`, `hb_compVariableAdd`
  copia o tipo no registro local. O caminho de classe pode procurar o
  nome da classe e emitir aviso de classe desconhecida.
- `hbmain.c:1076–1337` limita o catálogo de classes, métodos e funções
  declaradas a `iWarnings >= 3`. A procura e substituição da duplicata
  são internas. Há escrita, procura para manter o catálogo e liberação.
  A leitura dos consumidores desta revisão e os testes não demonstraram
  checagem geral de atribuição, retorno ou uso de assinaturas por chamada.
  `src/compiler/hbfunchk.c` fornece a checagem separada de aridade de
  intrínsecos. `cmdcheck.c` separa warning level de exit level.
- `harbour.y:838–868` aceita tipos em algumas formas de expressão e
  devolve o nó original nessas alternativas. Isso não fundamenta uma
  conversão. `include/hbclass.ch` expande membros em declaração de
  compilação e chamada a `AddMultiData`. Esta repassa o tipo no
  `src/rtl/tclass.prg`. O setter é instalado por
  `src/vm/classes.c:3084` com `hb_clsGetItemType`, e o acesso em
  execução confere o item antes de armazenar. O ramo incompatível
  da fixture prova o efeito desse caminho para aquele membro.
- Em chamadas diretas, as produções de `NilValue` e
  `EmptyExpression` preservam a distinção antes da emissão.
  Em `include/hbexprb.c:207–252`, os dois handlers emitem
  `HB_P_PUSHNIL` quando empilham seus valores. O caminho de lista
  vazia e a aridade efetiva ainda dão outra evidência. O `DO` já
  constrói NIL em certas produções (`harbour.y:1965`). A etapa 88
  não recupera a intenção original após essa perda.
- No perfil misto, GNU ld associa `main.o` a `middle.o` e
  `middle.o` a `leaf.o` pelo archive selecionado. A origem expandida
  fica no PPO e no PPT emitidos pela receita direta equivalente de
  investigação. O PPT registra uso e expansão, sem coordenada da
  definição de cada token. A definição do CH é referência revisada
  de fonte. A pilha de erro em execução registra a linha de `Main`.

## Escopo e decisões pendentes

A anotação externa é texto do operador associado à evidência do ensaio.
Para locais e parâmetros, `observer.c:447` transporta a declaração
e seu dono, usando o sítio da implementação oficial. O laboratório
consulta a CLI pública e associa posições revisadas aos IDs dessa
geração, sem decidir por nome. O evento `decl` não carrega o tipo.
Retornos e membros continuam pendentes. O controle de snapshot troca entrada de
assinatura, bytes de CH transitivo e identidades de produto e provedor.
A edição de assinatura é um controle conservador por bytes. Resolver a
assinatura que mudou requer o produtor oficial.

A conversão usa `Val`, `hb_ntos` e teste explícito no aplicativo
sintético, no domínio que a fixture decidiu verificar. Para Harbour
em geral, aceitação de separadores, conversão de NIL, parâmetros
omitidos e passagem por referência continuam escolhas pendentes.
Preservar a distinção quando o produtor a fornece ou relatar a perda
são alternativas verificáveis. Campos obrigatórios, atribuições por
ramo, retornos com erro e efeitos externos exigem decisão e evidência.

O inventário de 80E foi comparado por arquivo, consumidores e prazos.
Os novos consumidores são o coletor de saídas oficiais, o controle por sítio da CLI pública, um leitor de
JSON e o cliente de processo já existente. O protótipo de confiança
vira controle histórico da alegação feita pelo chamador. Nenhuma
sonda de 12C se tornou dependência operacional. O encerramento do
laboratório se dá pelo descarte do prefixo temporário.

Falhas de preparação: namespace negado no sandbox externo, corrigido
com execução autorizada e isolamento interno. `CatalogSecond`
substituiu `Second`, que o compilador recusou por colidir com
SECONDS. O primeiro nome de saída do archive duplicou o prefixo
`lib`. O primeiro build hbtest apontava para workdir inexistente.
O trace do PP requereu caminho de saída em diretório para que PPO
e PPT pudessem ser coletados separadamente. O primeiro índice direto
da ABI 10 recusou hbclass.ch ausente. O controle corrigido inclui
explicitamente o diretório oficial e registra essa receita.
