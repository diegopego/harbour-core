# Refatoração de projetos Harbour

**Objetivo** — encontrar referências e preparar renomeações verificáveis no
fonte original de aplicações com vários .prg e .ch. Usar o PP, o parser e
a resolução de símbolos do Harbour. Preservar as decisões do programador
sobre traduções, configurações e isolamento de código dinâmico.

**Retomar em seguida** — comparar o índice de mensagens com as tabelas da
VM em [classes.c](../../src/vm/classes.c) usando
[os casos de herança](../../tests/ast/messages/models.prg).
Partir do caso em que renomear só Especial:Valor mudou sete resultados
sem erro de compilação. Repetir com a ordem das bases invertida e com
Self, Super e classe-base qualificada. Verificar quais dados vêm da
declaração expandida e quais só existem no despacho em execução.

## Caminho de volta ao objetivo

| Trabalho | Evidência já disponível | Próxima decisão |
|---|---|---|
| Rotinas e locais | [Índice](../../tests/ast/project_symbols.py) e prévia para rotinas, com origens e perfis | Ampliar a prévia depois de validar a cobertura dos consumidores. A busca de locais ainda não equivale a uma renomeação |
| Métodos e propriedades | [Busca parcial](../../tests/ast/messages.py), homônimos e herança múltipla | Delimitar uma família de métodos e testar a preservação dos despachos antes de propor alterações |
| Origem no PP | [Sonda](../../tests/ast/pp_flow.py) e teste de estado acumulado na seção 41 do [diário](identity.md) | Para os casos de classe que perderam a posição original, avaliar os pontos que alimentam -p+, com concatenação e conversão em string. Registrar entradas e saídas sem reimplementar o PP |
| Contratos e hashes | [Contratos explícitos](../../tests/ast/shapes/source_contracts.py) e referências de campos | Reutilizar o índice para uma prévia por contrato com chaves literais, incluindo declarações em .ch |
| Integração | [Fronteira dinâmica](boundary.md) e ensaios com hbhttpd | Validar prévias em cópias e conferir recompilação por perfil, diferenças e comportamento. Manter adesão opcional |

A entrega continua sendo uma ferramenta que permite revisar mudanças.
As prévias atuais são experimentais. A comparação de HRBs não cobre
clientes externos, perfis omitidos ou nomes construídos em execução.

## Investigações que podem avançar separadamente

- [Estado e expansão do PP](pp-expansion.md). Preservar o contador, o
  separador, o marcador de referência e os limites como exemplos
  reproduzíveis. O acúmulo já foi aplicado à busca de rotinas. Retomar
  a pesquisa de estado quando surgir outra transformação a validar.
- O catálogo de marcadores de casamento e de resultado continua pendente.
  Marcadores são partes de regras. Um inventário de todas as diretivas
  teria escopo maior. Nenhum dos dois é pré-requisito para retomar a VM.
- [Propostas de linguagem](design.md). Contratos adicionais e semântica
  de valores permanecem propostas independentes das prévias de rotinas.

Ao abrir uma investigação, registrar no diário o problema concreto, a
evidência procurada e a tarefa para a qual se volta. Atualizar aqui a
próxima decisão quando o teste responder à pergunta.

## Backlog de extensibilidade

- [D1 — Diagnósticos e políticas](diagnostics-agents.md#d1--separar-diagnóstico-da-linguagem-e-política-do-projeto).
  Começar pelo uso de `=` em atribuições quando a proveniência estiver
  disponível. Avaliar escopo dinâmico separadamente da ambiguidade.
- [A1 — Consultas para agentes e editores](diagnostics-agents.md#a1--consultas-e-refatoração-para-agentes-e-editores).
  Usar a loja como referência de repetibilidade. Evoluir a API à medida
  que o compilador exportar vínculos e cobertura para o índice.
