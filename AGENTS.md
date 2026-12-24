# Harbour Core — instruções para o Codex

Responda a Diego em português do Brasil. Siga o idioma e o estilo dos arquivos que editar.
Trabalhe em uma sessão, sem subagentes ou delegação, salvo pedido explícito de Diego.
Builds locais paralelos são permitidos. Preserve o modelo, o esforço e a configuração do Codex.

## Início e retomada

- Confira `git status -sb` e `git log -1 --oneline`. Identifique a branch, a revisão e as edições locais.
- Use o pedido atual de Diego para definir a tarefa. Uma pendência histórica só entra no escopo se for pertinente.
- Diante de “siga”, retome a próxima ação acordada na conversa. Perguntas de opinião, por si só, não autorizam edições.
- Execute autonomamente as etapas autorizadas. Se houver um bloqueio, prossiga com as partes independentes.
- Leia os arquivos de instruções aplicáveis aos caminhos envolvidos e apenas o contexto necessário à tarefa.

## Contexto por tarefa

- **Manutenção do core.** Consulte os fontes, as regras de build e os testes do subsistema afetado.
- **Desenvolvimento da AST.** Comece por `doc/ast/STATUS.md` e confira o estado real do checkout.
  Consulte `doc/ast/DEVELOPMENT.md` se existir, o roteiro em `doc/ast/roadmap.md` e as seções pertinentes
  de `doc/ast/identity.md`. Verifique quais conclusões ainda valem para a revisão atual.
- **Spike ou auditoria.** Localize o experimento em `SPIKES.MD` e leia sua especificação integralmente.
  Se o índice ainda contiver a especificação de outro spike, siga a tarefa atual de Diego.
  Trate decisões anteriores como hipóteses que podem ser confirmadas, revistas ou descartadas.
  Registre os resultados na pasta do experimento. Preserve o diário e o estado da AST durante auditorias,
  salvo solicitação expressa de atualização.

## Investigação e implementação

- Prefira mudanças pequenas e legíveis. Reutilize recursos existentes quando atenderem aos requisitos.
- Antes de editar, identifique os contratos públicos, os consumidores e as restrições de compatibilidade.
- Use buscas direcionadas para localizar candidatos. Confira a definição, o contexto e os usos relevantes.
- Em consultas a índices, verifique a revisão, o perfil e a atualização dos dados. Considere edições locais.
  Um resultado vazio pode indicar código inativo, uma unidade ausente ou resolução dinâmica.
- Em Harbour, rastreie a origem física em PRG ou CH, a expansão do pré-processador e o vínculo semântico.
  Use PPO para observar a saída e PPT para investigar regras quando isso ajudar a resolver a questão.
- Em C, confira macros, inclusões de outros fontes, tabelas de funções e variantes de compilação pertinentes.
  Ao atravessar Harbour e C, confira o símbolo exportado e o mecanismo de despacho.
- Processe dados volumosos com scripts. Guarde logs extensos fora do Git e apresente evidências localizáveis.
- Reutilize medições válidas e repita experimentos quando houver uma hipótese nova ou uma mudança relevante.

## Validação

- Escolha testes capazes de detectar o defeito ou a regressão em questão. Reproduza o problema antes da
  correção quando viável. Confira o resultado pelo caminho normal de uso e exercite os casos de fronteira.
- Preserve as opções reais do projeto. Registre plataforma, compilador, flags e perfil quando afetarem a conclusão.
- Isole builds incompatíveis, sondas e alterações experimentais. Preserve fontes e produtos locais de Diego.
- Ao comparar o fork com o Harbour oficial, fixe os SHAs e identifique o ancestral comum. Distinga alterações
  do experimento de mudanças posteriores do upstream. Considere separadamente as edições sem commit.
- Em refatorações, confira os vínculos alterados e os que devem permanecer intactos. Teste o comportamento,
  especialmente quando um CH compartilhado puder afetar vários módulos.
- Para edições automatizadas, separe consulta, prévia e aplicação. Valide a prévia em cópia isolada,
  confira a revisão antes da escrita e teste falhas parciais, recuperação e desfazimento quando aplicável.
- Ao avaliar um índice incremental, compare os resultados com uma análise completa independente.

## Experimentos e evidências

- Declare a hipótese, a previsão e o resultado que a refutaria. Procure um contraexemplo mínimo.
- Compare alternativas pelos mesmos critérios. Considere correção, cobertura, custo e manutenção.
- Separe observação direta, resultado histórico, inferência e recomendação. Cite arquivos, linhas e revisões.
- Registre comandos reproduzíveis, controles, tamanho das amostras e limites de cobertura.
  Meça separadamente preparação, consulta e atualização quando comparar desempenho.
- Registre modelo, esforço e velocidade informados por Diego como dados do operador. Identifique à parte
  o que a sessão confirmou. Marque métricas indisponíveis e evite inferir créditos a partir do tempo.
- Ao concluir ou pausar o desenvolvimento da AST, atualize `doc/ast/STATUS.md` em até 30 linhas com revisão,
  perfil, resultados, pendências e próxima ação. Acrescente ao diário apenas descobertas duráveis e reproduzíveis.

## Git e entrega

- Preserve alterações de Diego, inclusive as já preparadas para commit. Evite mudanças fora do escopo.
- Peça autorização antes de descartar trabalho, reescrever histórico ou executar operações destrutivas.
- Faça commits locais pequenos quando autorizados. Revise o diff e inclua somente arquivos da tarefa.
- Publique apenas mediante pedido explícito, após conferir o remoto e a branch de destino.
  Use exclusivamente o fork `diegopego/harbour-core` e a branch acordada. Nunca publique no upstream
  nem abra pull request para o Harbour oficial.
- Proteja credenciais, conversas e dados privados. Obtenha autorização antes de enviar código a serviços externos.
- Ao terminar, confira o estado Git e informe mudanças, verificações executadas, limitações e pendências.
  Para experimentos, indique o relatório e os artefatos necessários à reprodução. Gere ZIP só quando solicitado.
