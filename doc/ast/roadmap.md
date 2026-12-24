# Refatoração de projetos Harbour

**Objetivo** — encontrar referências e preparar renomeações verificáveis no
fonte original de aplicações com vários .prg e .ch. Usar o PP, o parser e
a resolução de símbolos do Harbour. Preservar as decisões do programador
sobre traduções, configurações e isolamento de código dinâmico.

## Trilha de continuidade

O objetivo continua sendo a refatoração de fontes físicos de aplicações
Harbour. Este mapa resume o percurso e aponta para as evidências. Para
retomar depois de uma conversa paralela, leia a última linha da trilha e
o [STATUS](STATUS.md). O diário conserva as reproduções completas.

| Marco, em ordem de pesquisa | Resultado e ligação com o plano |
|---|---|
| [25–50 — identidade, contratos e estado do PP](identity.md#experimento-25--identidade-entre-módulos) | Hashes, regras compartilhadas, registros e MATCH mostraram a necessidade de identidade explícita, proveniência e dependências. Propostas de linguagem ficaram no backlog. |
| [51–69 — despacho, tipos e índice de projeto](identity.md#51-mesmo-resultado-outro-método) | Uma renomeação pode alterar o método executado mesmo compilando. Ensaios de receptores, tipos nominais, exportações, prévia conjunta e perfis do hbmk2. |
| [70–81 — autoridade do compilador](identity.md#70--quem-decide-a-forma-do-for-each) | Expressões, reduções, vínculos de variáveis, rotinas e origens do PP. Prévia em cópia, recusa de origem compartilhada com texto ou seletor. |
| [82–90 — consolidação inicial](identity.md#82--sessão-do-índice-e-vida-útil-do-estado-do-pp) | Sessões, invalidação, transações recuperáveis, escala, regeneração do parser e preservação de NEXT. Ponto de transferência 61191fa. |
| [91–92 — linha de base e argumentos por referência](identity.md#91--quais-reduções-ausentes-podem-carregar-referências) | Base reproduzida, 460 para 528 reduções na união de perfis. Renomeações de array e rotina por CH verificadas em execução. |
| [93 — desvio: contador e diretivas indiretas](identity.md#93--diretivas-que-instalam-diretivas-e-o-instante-da-expansão) | DYNVAL, expansão exaustiva, marcadores e regras em vários níveis. Spike com alterações do core guardadas como [patch e testes](../../experiments/pp/counter/README.md). API genérica ainda em aberto, fora da consolidação. |
| [94–96 — retorno: custo e recuperação](identity.md#94--custos-da-prévia-http-com-sessão-aquecida) | Prévia comparada à análise completa. Decodificação medida. Atualização após escrita, revisão de perfil e undo interrompido exercitados. |
| [97–98 — nomes contextuais e indexação](identity.md#97--step-e-to-como-delimitadores-e-nomes-no-mesmo-for) | STEP e TO preservam delimitadores e referências. Indexação de literais com -ks comprovou dependência de perfil e despacho da VM. |
| [99–100 — desvio encerrado: flags e compatibilidade](identity.md#99--critério-de-escolha-do-perfil-e-o-caso-de--ks) | Priorizar diagnósticos e intenção explícita em modo Harbour. -ks desligado no perfil recomendado e disponível para sobrecarga deliberada. Preservar opções reais de projetos existentes. |
| [100 — voltar à refatoração](identity.md#100--retomar-o-plano-pelo-vínculo-eliminado-na-redução) | 548/656 observadas na união histórica. Restam oito casos de aceitação em aberto. A perda de vínculo físico antes da emissão de p-code em array literal e IIF constante passa à frente da contagem de regras. |
| [101 — ponto atual: vínculos descartados](identity.md#101--identidade-léxica-de-variáveis-descartadas) | Variáveis em elementos de array e ramos IIF descartados têm identidade léxica no fluxo 7. CH, captura, sombreamento e undo verificados. Chamada de rotina descartada ainda perde a referência. |

### Onde estamos nas etapas

| Etapa | Situação | Marco de saída |
|---|---|---|
| 0. Linha de base | Reproduzida | 5.033 verificações hbtest e suítes de consolidação aprovadas. |
| 1. Reduções | Classificação inicial feita, oito casos de aceitação em aberto | Justificar as lacunas relevantes no perfil recomendado. |
| 2. Referências difíceis | Em curso | Tratar os usos descartados na redução, validar origens, escopos e conflitos. |
| 3. Prévia HTTP | Medição e primeiro ajuste concluídos | Repetir equivalência e escala depois de mudar a coleta de vínculos. |
| 4. Transações | Recuperação e desfazimento exercitados | Revalidar prévia, escrita, recuperação e índice com os novos vínculos. |
| 5. Revisão final | Pendente | Confrontar as três fases com seus critérios de conclusão e declarar os limites restantes. |

### Próxima retomada

1. Resolver a referência de rotina descartada da seção 101, incluindo
   estáticas, públicas e usos por CH. Usar resolução final sem inserir
   slots na VM. Investigar outros descartes com risco para refatoração.
2. Voltar às oito pendências de aceitação, priorizando risco de perder
   referências. Evitar ampliar a linguagem apenas para aumentar cobertura.
3. Reexecutar as suítes de índice e transações e fazer a revisão das três
   fases. Só então retomar herança, diagnósticos e propostas de linguagem.

Ao mudar de frente, atualizar a trilha com o novo marco, apontando para o
diário. Registrar o ponto de retorno em STATUS. A trilha é um índice dos
resultados, sem repetir os experimentos.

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

As seções 100–101 demonstram a perda de usos físicos e recuperam a
identidade de variáveis em dois descartes. Resolver as referências de
rotinas e verificar outras reduções com risco antes de concluir as fases.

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
