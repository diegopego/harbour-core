# Arquitetura

O build valida o checkout contra os objetos dos fontes oficiais e
aplica um patch consolidado apenas aos arquivos necessários em uma
área temporária. Produz o compilador de referência e o instrumentado
com as mesmas opções de C e tabelas Bison. A variável de ambiente
passada por subprocesso ativa o observador na segunda variante.

```mermaid
flowchart LR
  S["PRG, CH e perfil"] --> C["Compilador oficial instrumentado"]
  C --> P["Produtos públicos"]
  C --> T["Eventos nativos versionados"]
  T --> V["Validação, identidade e origem"]
  V --> D["Geração SQLite transacional"]
  S --> F["Revalidação da revisão e dependências"]
  D --> Q["CLI de consulta"]
  F --> Q
```

| Camada | Evidência e fronteira |
| --- | --- |
| PP e Bison | Marcam o objeto token na leitura física e passam eventos de origem pela pilha de localizações. O resultado de regra, cópia de argumento, literal e concatenação vêm do PP nativo. Bytes físicos e transformações são registrados separadamente. |
| Descritores | A ação sintática identifica a origem. A inserção em `pLocals` ou `pStatics` dá a categoria. O descritor devolvido por `hb_compVariableFind` sustenta o vínculo. A origem permanece lateral ao nó nativo. |
| Operações | Push, pop e endereço ficam associados ao nó gerador. As rotas de operadores registram decisões que podem omitir push ou pop. A reescrita nativa de atribuição preserva a posição de leitura antes de liberar o nó substituído. |
| Blocos | A ação de abertura registra identidade lexical. A criação nativa do quadro confirma seu pai. `PHB_CBVAR` é seguido até a materialização em `PHB_HVAR`. O compilador cria e reaproveita o descritor destacado no quadro externo, levando à declaração fonte. A geração da tabela comprova o slot emitido. |
| Rotinas | A ação registra a declaração FUNCTION ou PROCEDURE do quadro aceito, com visibilidade. Os geradores selecionam o `PHB_HSYMBOL` para chamada ou referência. Ao encerrar a unidade, a associação nativa `pFunc` e sua marca LOCAL determinam o destino intramódulo. |
| Consumidor | Valida tipos, ordem de vida, alcance de capturas, origem e perfil. Deduplica eventos por identidade física, retém colisões como lacunas, grava fatos e atualiza o ponteiro na mesma transação. |
| Consulta | Reabre SQLite em processo novo, seleciona perfil e geração e revalida dependências antes de apresentar fatos atuais. A leitura histórica é explícita. |

Essa consolidação usa um runtime local e um patch sobre a revisão
oficial. Os casos publicados do 17 e 18 e a ferramenta de inventário
do 16 são referências da bateria. Nenhum resultado antigo alimenta
o índice. A coleta fica separada dos artefatos posteriores de objeto,
link, VM e macrocompilador.

As tabelas laterais C seguem o tempo de vida do descritor nativo.
A busca linear e o transporte do conteúdo integral dos documentos
são adequados ao recorte medido. Uma implementação para cargas
maiores deve primeiro medir o custo de lookup, I/O e retenção por
perfil. O compilador integrado opera em um processo por invocação. A reentrância fica fora desta prova.
