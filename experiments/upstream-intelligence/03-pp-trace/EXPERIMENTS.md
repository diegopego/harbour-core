# Previsões e critérios de refutação

Registro anterior às execuções da matriz. O alvo de avaliação é o identificador
de cada chamada sentinela, além dos fragmentos no controle de concatenação.
Intervalos são absolutos, em bytes, com fim exclusivo.

| Pergunta | Previsão | Refutação |
| --- | --- | --- |
| 1. Identidade na cópia | PAIR emite índices de marcador 1,2 e 2,1. DOUBLE repete o índice e o ID de entrada, com destinos distintos. | Ordem indistinguível, origem inconsistente, destino reutilizado ou falha do teste negativo. |
| 2. Identidade no consumo | Só a cópia perde informação de sobrevivência, em particular no JOIN aninhado. Observar identidade no retorno de tokenGet permite seguir PAIR e encadear cópias regulares sobreviventes. | Vínculo atribuído a token descartado, ID herdado após liberação, paridade pública quebrada ou cadeia incompatível com C. |
| 3. Intervalo físico | A cópia sozinha não contém coordenadas. Uma variante pode atribuir byte range apenas a keywords físicos em linhas com prefixo preservado, inclusive a fixture CRLF com tabulação e UTF-8. | Divergência do gabarito fixo, intervalo para resultado sintético/concatenado, inferência a partir de texto, ou paridade quebrada. |

A executa a sonda pública de 02, compilada com o núcleo oficial do checkout.
Uma segunda ligação com a biblioteca local mede a compatibilidade dos insumos.
C altera um intervalo por vez e compara a ordem das chamadas e a saída nativa.
B recebe somente os argumentos da sonda pública e o destino da trilha.
O avaliador consome os eventos após o término do processo. O gabarito fixa
a ordem de origens esperadas e a edição de cada intervalo antes dos testes.

Para separar o custo fixo do incremental, medir processos independentes com
zero e 128 expansões da mesma regra, incluindo escrita e serialização, em
rodadas intercaladas. Registrar mediana e volume por modo, com a mesma
configuração de compilação para o núcleo oficial e as variantes.

## Observação inicial, antes de instrumentar o retorno

A variante só de cópia foi ligada em objeto explícito e executada em
`nested.prg`. Em OUTER saíram as relações 1→2 e 3→4. Em JOIN as entradas
2 e 4 viraram 5 e 6. O PPT nativo registrou a concatenação `Left Hit`
em `LeftHit`. A trilha registrou liberação tanto de 6 quanto de 5.
Só o momento da liberação não identifica qual token a API entregou.
Esse contraexemplo motivou observar o retorno e invalidar a identidade
quando o PP reescreve o valor de um token existente.

## Refutação da previsão sobre índices

A primeira rodada de PAIR invertido refutou a previsão `2,1`. O ramo
`hb_pp_resultMarkerNew` atribui o índice ao encontrar pela primeira vez
cada marcador no resultado, e propaga o índice para o padrão de entrada.
Os dois índices são `1,2` nas duas variantes. No mesmo ponto da cópia,
`pMatch->value` guarda o identificador do marcador de resultado já
reconhecido pelo PP. O teste revisado exige `a,b` e `b,a` por nome,
preserva o índice nativo no evento e usa C para confirmar suas origens.
