# Protocolo dos experimentos

Critérios registrados antes da execução dos casos abaixo. O script guarda
eventos brutos, PPO/PPT, saídas e binários em diretório temporário e publica
os recortes estruturados. A, B e C são as três árvores do relatório.

| Caso | Hipótese e previsão | Sucesso e critério de refutação | Evidência |
| --- | --- | --- | --- |
| E1 · IIF, across PRGs | A chamada eliminada permanece no texto e no PPO, mas some da visão baseada em emissão. | Comparar chamadas viva e eliminada para o mesmo destino. Um vínculo de rotina na posição eliminada refuta a perda. | Fonte, PPO, registros de origem, índice, HRBs |
| E2 · Captura | Uma referência em bloco executável identifica a declaração externa e tem slot destacado. | Captura e declaração têm mesmo símbolo nesta unidade. Ausência ou símbolo diferente refuta. | Declaração, vínculo e execução |
| E3 · CH compartilhado | Um literal físico do CH pode vincular duas rotinas estáticas diferentes. | Mesma origem, destinos por módulo e prévia recusada. Destino único ou prévia positiva refuta. | Eventos, índice e prévia |
| E4 · Expansão múltipla | Uma captura de comando pode gerar duas chamadas com a mesma origem física. | Duas ocorrências em um intervalo. Quantidade ou origem diferente refuta. | PPO/PPT e ocorrências |
| E5 · Edição incompleta | Há dados parciais, mas o commit e a consulta da geração anterior falham. | Comparar arquivo válido, erros isolados, funções recuperadas e restauração. Commit inválido ou consulta da geração antiga refuta o contrato. | Diagnósticos, eventos, estado da sessão |
| E6 · CH transitivo | Uma edição no include folha recompila só os consumidores ativos e iguala uma análise independente. | Comparar o estado completo em cada edição com cache novo. Divergência ou conjunto diferente de recompilações refuta. | Registros de entrada, cache, estados |
| E7 · Homônimos | A rotina estática do módulo tem precedência sobre a exportação homônima, sem colapsar as duas. | Conferir destinos e stdout. Associação ao export no módulo com static refuta. | Índice e execução |
| E8 · Dinâmica | Uma chamada pelo texto procurado em runtime pode invocar a rotina sem vínculo estático com ela. | O nome vem do argumento; dois argumentos escolhem comportamentos diferentes. Aresta estática certa para um dos dois refuta. | Índice e execução |
| E9 · Renomeação (inédito) | Uma prévia pode editar todas as ocorrências que conhece, passar o teste de recompilação e mudar o efeito de uma consulta à tabela dinâmica. | Reproduzir a prévia e tentar validar a transação com HRB. A hipótese sobre a garantia transacional só se sustenta se essa validação aceitar. | Prévia, validação, builds, stdout |
| E10 · Identidade (inédito) | Um símbolo local idêntico pode mudar de ID ao inserir uma declaração em rotina independente. | ID da declaração e do vínculo mudam juntos. Permanência do ID refuta. | Pares de eventos das duas revisões |
| E11 · Perfil (inédito) | O mesmo literal do CH liga a destinos diferentes em dois perfis da mesma unidade. | Rodar com e sem flag, comparar origem e destino. Mesmo destino refuta. | Perfil, índice, origem e builds |
| P1 · Observação antecipada | Uma chamada com nome estático pode ser registrada ao construir a expressão sem criar slot. | Recuperar a posição de E1 mantendo bytes do HRB e diagnóstico. Alteração no produto, ausência do evento ou registro confundido com vínculo refuta a prova. | Patch isolado, eventos e comparativo de compiladores |
| E12 · Regras do PP | Comandos e traduções curtos aceitam abreviação; formas com X exigem o nome inteiro. Uma macro parametrizada pode alimentar dois níveis de regra. | Comparar PPO e rastros de A/B/C. Aceitação da abreviatura da forma X como a mesma regra ou divergência dos controles refuta a hipótese para esta amostra. | PPO/PPT e eventos expand |

As latências usam relógio monotônico. Separe criação do observador, primeiro
refresh frio de cada sessão, refresh depois de editar PRG ou CH, pesquisa
de ocorrências e prévia. Compare os estados completos fora da janela medida.
Registre amostras e quartis inclusivos. RSS do processo Python e volume dos
streams compactados são medidas distintas e não equivalem à memória total
do sistema nem ao espaço de um índice persistente.
