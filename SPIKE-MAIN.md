# Marco 18B — Inteligência semântica intramódulo

## Objetivo e base

Evoluir o ciclo operacional dos Upstreams 17 e 18 para uso experimental
do Codex em manutenção de Harbour Core. Base obrigatória
`ad5a6b1f73f665f22fbc84b610e511ea2aacfe98`. Preserve o Upstream 18
publicado. Trabalhe em `experiment/upstream-18b-intramodule` no checkout
atual. Os únicos caminhos versionados autorizados são este arquivo e
`experiments/upstream-intelligence/18b-intramodule/`. A cópia em SPEC.md
deve ser idêntica. Registre GPT-6.2 Sol, esforço Medium, velocidade
Standard como configuração declarada pelo operador. Trabalhe sem subagentes.

## Autoridade e implementação

O compilador oficial decide léxico, PP, reduções, escopos, resolução
e emissão. Observe essas decisões no ponto nativo. Não implemente
alternativas nem reutilize a AST exploratória. Use Python para
automação, transporte, validação, armazenamento e consulta. Nunca
resolva por grafia, proximidade, ordem de emissão ou contagem de
tokens. Distinga origem física, decisão semântica, emissão e execução.

Integre no mesmo fluxo as seguintes capacidades, com provas positivas
e limites reproduzíveis.

- Parâmetros formais, LOCAL, STATIC de função e módulo, parâmetros
  de bloco, funções, procedimentos e proprietários lexicais. Preserve
  descritores distintos de homônimos e isole unidade, perfil, documento,
  revisão e geração.
- Consulta direta e inversa, leituras, escritas, inicializações,
  operações compostas, incrementos, decrementos e endereço. Conte
  intervalos físicos distintos na mesma linha. Separe múltiplos eventos
  referentes à mesma posição. Preserve vínculos com acesso indeterminado.
- Blocos comuns e aninhados, parâmetros e referências externas ao quadro,
  captura de LOCAL e relação nativa entre descritor destacado e declaração.
  Use a prova experimental do Upstream 12 como fundamento.
- Declarações, chamadas diretas, referências a funções, funções STATIC,
  chamadas recebidas e originadas e referências externas sem destino
  comprovado. Observe o símbolo selecionado e o destino local quando
  comprovado pelo compilador, conforme Upstream 13.
- Origem física, linha e coluna em bytes base 1, intervalo semiaberto
  absoluto base 0, revisão, origem de tokens, expansões relevantes,
  composição de identificadores, dependências de headers, condicionais,
  perfis e diagnóstico de origem incompleta ou ambígua. Priorize
  vínculos corretos quando a origem não puder ser projetada.
- Transporte versionado, SQLite, consultas em novo processo, revalidação
  de PRG e CH, sombreamento de include, perfis, transação, rejeição de
  coleta incompleta ou atrasada, histórico, recuperação e idempotência.
- CLI JSON compacta para posição, declaração, inversa, proprietário,
  símbolos, funções, chamadas, referências de funções, capturas, atualidade
  e atualização. Mantenha proveniência opcional e navegação por coordenadas
  ou seletores resolvidos na própria interface.

Identifique vínculo comprovado ou desconhecido, acesso comprovado ou
indeterminado, origem incompleta, cobertura parcial, geração atual,
desatualizada ou histórica e compilação inválida. Uma inversa vazia
conta somente a evidência observada. Candidatos não são destinos.
Não afirme segurança de renomeação. Identidades de gerações antigas
só devem resolver em contexto explícito.

## Validação

Versione gabaritos independentes da saída para positivos e abstenções.
Cubra homônimos, escopos, expressões complexas, perfis, edições,
diagnósticos, falha do observador, corrupção de transporte, interrupção
da transação, coleta atrasada e reprodução. Incorpore os controles
do 17 e do 18 à execução do observador ampliado. Preserve os casos
reais e reservados anteriores e acrescente amostra real e reservada
para as capacidades novas. Teste troca de vínculo com posição
inalterada, históricos e IDs de gerações distintas.

Compare o oficial com o instrumentado desligado e ligado, incluindo
gc0, gc3 e diagnóstico inválido. Compare status, stdout, stderr e
produtos públicos. Confira tabelas e tokens do Bison. Faça duas
rodadas limpas e compare projeção lógica, integridade SQLite, chaves
estrangeiras, inventário, ignorados e staging. Informe cobertura
observada, vínculos corretos e incorretos, referências ausentes,
duplicações e abstenções com denominadores locais. Meça coleta,
ingestão, consulta, atualização, bytes das respostas e armazenamento.
Um falso vínculo ou geração histórica devolvida como atual impede
aprovação integral. Registre lacunas no relatório.

## Ambiente e publicação

Use /tmp para builds, caches, SQLite, fixtures mutáveis e transportes.
Crie área exclusiva com mktemp, limpe em saída, erro ou sinal e
preserve o status. Materialize os arquivos individuais necessários.
Verifique a proveniência contra `harbour/core`
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Preserve Core e headers,
branches anteriores, mudanças locais, ignorados e staging alheio.
Não use clones, worktrees, cópias da árvore, exportações completas,
laboratórios ocultos, reset destrutivo, clean, stash automático ou
rebase. Leia AGENTS.md aplicável, sem alterá-lo. Não instale
globalmente nem execute aplicações do usuário.

Atualize SPEC.md, PLAN.md, PROGRESS.md e DECISIONS.md ao avançar.
Entregue README.md, ARCHITECTURE.md, CONTRACT.md, REPORT.md, código,
testes, gabaritos, fixtures, reprodutor, exemplos CLI e evidências
auditáveis. Documente arquitetura, capacidades demonstradas,
parciais ou pendentes, decisões, controles, paridade, medições,
correções, limites, exemplos reais, reprodução, adequação ao Codex,
evolução futura, histórico e links permanentes. Revise com cmp,
git add explícito, git diff --cached --stat e --check nos dois
caminhos autorizados e o diff integral contra a base. Faça commits
lógicos, sem commits vazios. Confira o destino efetivo e publique
exclusivamente o novo branch no fork `diegopego/harbour-core`
com push normal. Confirme o SHA remoto.

## Fronteiras

Ficam fora do marco a indexação integral, a resolução geral entre
módulos, integração completa ao build, bibliotecas e linkedição,
classes e mensagens completas, VM, macrocompilação, compilação
dinâmica, refatoração, MCP, editores, vetores, embeddings e comparações
com grep, regex ou modelos. Prossiga de forma autônoma pelas frentes
independentes e documente limites persistentes. Não inicie o Marco 19.
