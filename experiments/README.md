# Experimentos do fork

O catálogo reúne investigações reproduzíveis e aponta para os ensaios que
já vivem em [tests/ast](../tests/ast). A presença de um experimento aqui
não habilita uma funcionalidade no compilador.

## Pré-processador

| Pergunta | Ensaio |
|---|---|
| Um resultado dinâmico pode contar expansões por módulo? | [Contador nativo e geração de regras](pp/counter/README.md) |
| Quando uma troca de definição altera o destino de uma chamada? | [Estado e separadores](../tests/ast/destino/README.md) |
| Como capturar uma grafia ou um valor já expandido? | [Contador por regras](../tests/ast/contador) e [estudo do PP](../doc/ast/pp-expansion.md) |
| Como o marcador `<@>` afeta novos casamentos? | [Casos de referência](../tests/ast/marcador) |
| Como delimitar o escopo de regras temporárias? | [Blocos](../tests/ast/ppblocks/README.md) |
| O que se pode verificar com declarações geradas? | [Registros, uniões e MATCH](../tests/ast/ppmatch/README.md) |

## Compilador e refatoração

| Pergunta | Ensaio |
|---|---|
| Quais reduções carregam referências? | [Classificação com o Bison](../tests/ast/classify_reductions.py) |
| Quando uma origem física tem mais de um significado? | [Expansões e vínculos](../tests/ast/check_hooks.py) |
| O índice incremental coincide com uma análise completa? | [Sessão](../tests/ast/check_session.py) e [escala](../tests/ast/check_index_scale.py) |
| É possível recuperar uma edição interrompida? | [Transações](../tests/ast/check_transactions.py) |

## Como preservar um experimento

Use um branch local enquanto investiga. Ao preservar o resultado, indique
a hipótese, a revisão de controle, a reprodução, as evidências e os limites.
Se a prova altera o core, guarde o patch e aplique-o em uma cópia temporária.
Confira se a reprodução funciona sem o branch experimental. Registre a
decisão no [diário](../doc/ast/identity.md). Se a mudança entrar no core,
mantenha os testes de regressão junto à implementação e atualize este catálogo.
