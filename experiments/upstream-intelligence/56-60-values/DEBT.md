# Dívida após o Ciclo 8

| Prioridade | Lacuna | Evidência necessária |
|---|---|---|
| Alta | Prova de seleção em chamadas entre três unidades | Associar, no mesmo produto, as relocações e os slots de todas as unidades chamadoras. O contexto atual se ancora em uma unidade |
| Alta | Posição física para toda expressão e origem da expressão eliminada | Observar construção e substituição da árvore oficial e correlacionar intervalos emitidos antes e depois da otimização |
| Alta | Identidade de objetos e efeitos de referências, blocos e chamadas | Ligar origem de referência a captura, efeito e mutação sobre o destino. A análise de alias e mudanças de estado permanece fora deste ciclo |
| Alta | Caminhos através de instruções sem efeito de pilha modelado | Exercitar macro, sequências, FOR EACH, array, HRB, código nativo e receitas alternativas com gabaritos próprios |
| Média | Expansão de argumentos com cardinalidade dinâmica | Associar grupos na geração de chamada, instruções PUSHVPARAMS/PUSHAPARAMS e as contagens observadas pela VM |
| Média | Resumos recursivos e dependências de controle | Avaliar ponto fixo interprocedural e dependências por dominância. Medir a precisão em relação ao recorte por pilha de ocorrências |
| Média | Releitura e reconstrução derivada entre processos | Medir cache de resumo por geração e custo de invalidação sob cargas iguais. Preservar os snapshots e as evidências de link |
| Média | Junção de criação, passagem e execução de callback | Provar a identidade do invocado e conciliar a sessão com o produto e a ocorrência estática |
| Média | Lacunas cumulativas do Ciclo 7 | Acompanhar [dívida herdada](../51-55-calls/DEBT.md), incluindo a descoberta independente |
