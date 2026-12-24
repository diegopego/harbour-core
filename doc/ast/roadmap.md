# Refatoração de projetos Harbour

**Objetivo** — encontrar referências e preparar renomeações verificáveis no
fonte original de aplicações com vários .prg e .ch. Usar o PP, o parser e
a resolução de símbolos do Harbour. Preservar as decisões do programador
sobre traduções, configurações e isolamento de código dinâmico.

## Política para aplicações novas e para a pesquisa

Priorizar recursos e opções que tornem a intenção explícita e permitam
diagnosticar erros durante a compilação. A compatibilidade integral com
Clipper deixou de ser objetivo do perfil recomendado. Avaliar cada opção
pelo efeito sobre diagnósticos, código gerado e comportamento na VM.
A data de introdução e a aceitação de mais fontes não bastam para escolher
uma opção. Registrar a decisão com uma contraprova no diário.

- **Aplicações novas** — deixar `-ks` desligado (padrão, ou `-ks-` explícito).
  Ver seções 99–100. A sobrecarga deliberada de [] tem finalidade própria.
  Para texto, preferir operações explícitas de acordo com
  a unidade pretendida, caractere ou byte.
- **Migração** — propor alertas de compilação para práticas desaconselhadas,
  com posição, motivo e alternativa. Distinguir o uso comprovado de uma
  suspeita. Não presumir que esses alertas já existam.
- **Análise de projetos existentes** — respeitar o perfil efetivo do autor.
  Sinalizar opções desaconselhadas separadamente. Nunca trocar opções
  silenciosamente para analisar, validar ou aplicar uma refatoração.
- **Experimentos** — iniciar pelo perfil recomendado. Usar outros perfis
  como contraprova de compatibilidade ou migração quando houver uma
  pergunta específica. Separar seus resultados. Uma redução observada
  só com opção desaconselhada não é meta de cobertura do perfil recomendado.

## Plano de consolidação

Consulte o [estado atual](STATUS.md) para a revisão testada e a próxima
ação. O [diário](identity.md) guarda hipóteses, reproduções e limites.
As fases definem o que entregar. As etapas abaixo organizam o trabalho
que produz evidências para as três fases.

| Fase | Critério de conclusão no escopo declarado |
|---|---|
| 1. Estrutura nativa | Classificar lacunas das reduções, demonstrar a origem física dos casos suportados e comparar o compilador instrumentado com o controle. Usar o PP, o léxico, as ações e a resolução do Harbour sem reconstruir a gramática no consumidor. |
| 2. Índice incremental | Obter os mesmos vínculos de análises completas independentes após mudanças em PRGs, includes, perfis e exportações. Descartar atualizações parciais e medir estabilidade, memória e tempo por operação. |
| 3. Refatoração transacional | Revisar diffs e rejeitar revisões obsoletas, preservar vínculos afetados e intactos, verificar HRBs e comportamento, recuperar falhas e desfazer sem apagar edições posteriores. |

A aprovação do hbtest é uma evidência comum às fases. Para encerrar cada
uma, registrar os casos cobertos, os contraexemplos e os limites conhecidos.
O perfil ativo não abrange automaticamente clientes externos, ramos
inativos ou nomes construídos em execução. A substituição é por arquivo.

### Etapa 0 — Reproduzir a linha de base

Registrar revisão, ambiente e produtos anteriores. Compilar em cópia
limpa, executar hbtest e as cinco suítes do [STATUS](STATUS.md). Comparar
os observadores versionados e regenerados e isolar qualquer divergência
antes de mudar a semântica. Base reproduzida nas seções 86–91.

### Etapa 1 — Classificar reduções ausentes

Usar o [relatório do Bison](../../tests/ast/classify_reductions.py) e as
tabelas do próprio parser. Separar casos aceitos, dependência de perfil,
ações internas e diagnóstico. A seção 91 classifica as 196 ausências
iniciais. As seções 97, 98 e 100 resolvem 20 das 28 pendências iniciais. Priorizar
as que possam ocultar referências. Repetir a classificação se mudar a gramática.

### Etapa 2 — Exercer referências difíceis

Combinar módulos, cabeçalhos compartilhados e aninhados, classes geradas
por comandos, blocos com captura e sombreamento, macros, argumentos por
referência, rotinas públicas e estáticas e mudanças de perfil. Para cada
caso, prever o trecho editável e os vínculos que devem permanecer intactos.
Conferir PPT, eventos e HRBs conforme o caso. Em cópias, testar a recusa
ou executar antes, depois e após desfazer. Ver [origens e papéis](../../tests/ast/check_hooks.py),
[transações](../../tests/ast/check_transactions.py) e seções 76–81, 90, 92 e 96–98.

A seção 100 demonstra uma prévia incompleta quando a redução elimina um
uso físico. Resolver a identidade anterior ao descarte e validar o efeito
sobre o índice e a transação antes de declarar as fases concluídas.

### Etapa 3 — Decompor a prévia HTTP

Comparar cada [prévia aquecida](../../tests/ast/bench_session_preview.py)
com uma completa. Medir cópia, perfil, dependências, compilação, resolução,
edições simuladas, reanálise e comparação. Separar carga, atualização,
consulta, aplicação e desfazimento. Registrar medianas e amostras. A meta
experimental de 100 ms vale para atualização incremental. Ver seções 88 e 94.

### Etapa 4 — Consolidar as garantias de escrita

Partir da seção 86. Testar geração e revisão obsoletas, falha entre arquivos,
interrupção durante aplicação e reversão, edição concorrente e falha de
atualização do índice. Conferir o registro de recuperação, os bytes originais
e os resultados de uma nova sessão. Distinguir o estado da escrita da
disponibilidade do índice. Registrar o que exige intervenção do usuário.

### Etapa 5 — Rever as evidências

Atualizar o diário após descobertas duráveis e substituir o STATUS a cada
marco. Antes de encerrar a consolidação, confrontar os resultados das etapas
0–4 com os três critérios acima e listar explicitamente o que resta sem prova.
Preservar [experimentos](../../experiments/README.md) fora do build normal.

## Depois da consolidação

- Herança e despacho. Comparar o índice de mensagens com as tabelas da
  VM em [classes.c](../../src/vm/classes.c) usando
  [os casos de herança](../../tests/ast/messages/models.prg).
  Partir do caso em que renomear só Especial:Valor mudou sete resultados
  sem erro de compilação. Repetir com a ordem das bases invertida e com
  Self, Super e classe-base qualificada. Verificar quais dados vêm da
  declaração expandida e quais só existem no despacho em execução.
- Retomar [contratos de hashes](shapes.md) com identidade explícita,
  [cópia e clonagem](copy.md), imutabilidade, registros, uniões e MATCH.
- Avaliar políticas opcionais para [código dinâmico](boundary.md), Eval,
  macros e PUBLIC/PRIVATE com níveis desligado, aviso e erro e exceções
  por arquivo. Preservar a escolha do projeto sobre classes e bibliotecas.
- Investigar atribuição e comparação parcial sob SET EXACT, a divisão
  entre compilador e linter e o [custo dos diagnósticos](lint-cost.md).

## Investigações que podem avançar separadamente

- [Estado e expansão do PP](pp-expansion.md). Preservar o contador, o
  separador, o marcador de referência e os limites como exemplos
  reproduzíveis. O acúmulo já foi aplicado à busca de rotinas. Retomar
  a pesquisa de estado quando surgir outra transformação a validar.
- [Dicionário de marcadores de casamento e resultado](pp-expansion.md#9-dicionário-de-marcadores-do-pp).
  Um inventário de todas as diretivas teria escopo maior.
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
