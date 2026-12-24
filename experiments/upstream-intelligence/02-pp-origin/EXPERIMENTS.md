# Hipóteses e critérios de refutação

A usa Harbour com PPO (`-p`), PPT (`-p+`), dependências (`-gd`) e C real
(`-gc3`). B usa as funções exportadas de hbpp.h, contador de tokens,
callback de include, posição do leitor e saída oficial de PPO/PPT. Uma
chamada separada a lexNew/lexGet testa uma unidade léxica de buffer sem
expansão. C altera somente intervalos fixados no gabarito, recompila e
executa cópias de cada unidade e perfil.

| Hipótese | Controle e condição de refutação |
| --- | --- |
| B configura o mesmo PP que A nas fixtures | Comparação byte a byte de PPO e PPT em todos os casos e mutações. Uma diferença em qualquer par refuta a equivalência observada. |
| Texto expandido não identifica quantos usos físicos existem | Duas chamadas escritas contra DOUBLE com um argumento. Compare também PPT, posição, tamanho, tipo e espaços. Uma diferença em campos adicionais limita a equivalência à sequência. |
| Mesmo com PPT e dependências pode faltar a relação com cada argumento | Troque dois marcadores em uma regra que recebe dois argumentos idênticos. Compare todas as saídas de A e os registros públicos de B, com os mesmos nomes e linhas. Edite ambos os intervalos em separado. Um evento ou campo observável que distinga os pares refuta a colisão nessa via. |
| Include e perfil revelam o alcance potencial de uma edição, sem enumerar usos derivados | Dois PRGs incluem um CH que importa a regra em outro CH. Controle com e sem define, edições separadas no PRG e em cada ramo da regra. Uma enumeração direta das ocorrências filhas no perfil refutaria a lacuna. |
| Uma ocorrência pode depender de vários intervalos ou nascer em uma regra | Expansão aninhada, concatenação e literal introduzido pela regra. Edite cada fragmento e o literal em separado. Caso o PP rejeite a concatenação, a hipótese de múltiplas origens fica sem comprovação por esse caso. |
| Espaçamento léxico e posição do leitor não são intervalo físico | CRLF, tab e UTF-8 antes de dois alvos na mesma linha, mais string e comentário. O gabarito usa bytes originais e conta caracteres UTF-8 em separado. Uma API que devolva os dois intervalos corretos refuta a lacuna. |
| PP, emissão e chamada realizada são estágios distintos | IIF constante e condicional, com execução dos dois ramos do caso variável. Contar operações emitidas e eventos registrados pelas funções. |
| O perfil gera diferenças em interfaces oficiais | SEEK com regras embutidas e com std.ch sem e com HB_EXTENSION. Compare o hbpp autônomo e rode o controle DBFNTX/DBF do Upstream 01. |
| Controle de regressão | Compile e execute DOUBLE em main.prg original do Upstream 01 e verifique PPO/PPT e saída duplicate=6. |
