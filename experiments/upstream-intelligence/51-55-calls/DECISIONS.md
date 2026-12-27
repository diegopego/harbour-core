# Decisões do Ciclo 7

## Transição das especificações

1. Confirme o SHA aprovado, confira os bytes de `SPIKE-MAIN.md` e do
   `SPEC.md` do ciclo que termina e execute seu reprodutor antes da troca.
2. Fixe o SHA aprovado em `historical-specs.txt` para esse ciclo.
   Havendo uma referência anterior, compare os dois blobs antes de atualizá-la.
3. No reprodutor que passa a histórico, substitua a comparação com a raiz
   pela chamada obrigatória a `verify-spec.sh` para seu próprio ciclo.
   Confira a aceitação dos bytes originais e a recusa de uma cópia alterada.
4. Mantenha a comparação byte a byte com a raiz no reprodutor do ciclo ativo.
   Inclua raiz, novo SPEC e transição histórica no primeiro commit.
5. Passe o reprodutor histórico após a troca e confira as referências de todos
   os ciclos registrados. Conserve o objeto Git de cada referência.

## Gabarito prévio dos ensaios

| Etapa | Pergunta e gabarito | Controle |
|---|---|---|
| 51 | Cada `LocalLeaf` estático pertence ao PRG que o declara. Na expressão de Walk há duas chamadas físicas e uma produzida pelo CH | Seleção de raiz por nome é ambígua |
| 52 | `Choose` tem zero, um ou dois candidatos Harbour conforme os PRGs admitidos. A ordem dos dois archives C muda o provedor selecionado | Link sem provedor falha e nenhuma seleção é promovida |
| 53 | `@Unused()` é referência. `Sink` recebe uma referência e um bloco literal. `Eval` aparece como chamada e fica sem destino de callback correlacionado | O fato de passar a referência a Sink não demonstra uma execução do destino |
| 54 | Common tem ciclo próprio, LeftBranch e RightBranch formam ciclo e convergem em Common. Disconnected fica fora. Caminho mínimo a uma aresta sai do primeiro BFS | Orçamento unitário e profundidade unitária sinalizam truncamento |
| 55 | O corpo de Common passa a outro PRG. Chamadas anteriores permanecem no histórico e novos chamadores externos são candidatos. Alert em Core contém a chamada hb_gtAlert | Perfil com apenas other.prg continua atual, cliente recusa schema 2, CLI inexistente, símbolo desconhecido e dados obsoletos |

Os perfis sintéticos usam gc0, com um controle independente gc3.
A observação de link não executa seus produtos. O caso reservado é a
consulta direta instalada com perfil Make RTL para Alert.
