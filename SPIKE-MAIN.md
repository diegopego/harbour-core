# Marco 19 — Inteligência de projeto Harbour Core

## Missão e base

Evoluir o Marco 18B aprovado, commit `372ebafd94e5c620e9e9d877c143355a36fd4566`
de `experiment/upstream-18b-intramodule`, no branch
`experiment/upstream-19-project-intelligence` e diretório
`experiments/upstream-intelligence/19-project-intelligence/`.
Configuração declarada pelo operador: GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.

Entregar uma ferramenta cumulativa, operacional, reproduzível e consultável
pelo Codex. Preservar a inteligência intramódulo do 18B. Auditar integralmente
a arquitetura, contrato, decisões, relatório, implementação e testes da base.
Consultar os Upstreams 01, 06, 08, 13, 14, 15, 16, 17 e 18 conforme necessário,
sem repetir investigações concluídas. Antes de implementar, levantar lacunas
de identidade, geração, símbolos externos e projeção, estudar as provas
Harbour/C e a arquitetura de índice, definir evolução do esquema e etapas.

## Autoridade semântica

O compilador Harbour oficial decide léxico, PP, gramática, reduções, escopos,
variáveis, funções e expressões. Usar seus pontos nativos de observação.
Não reimplementar tais mecanismos, despacho, VM ou parser C. Não reutilizar
a AST exploratória do fork. Para C, empregar interfaces estruturadas e
evidências de compiladores, objetos, símbolos, relocações e linker oficiais.
Python pode orquestrar, validar, persistir e consultar essas evidências.
Grafia, proximidade ou similaridade não provam um vínculo. Distinguir
candidato, seleção do compilador, seleção de build ou linker e execução.
Consolidar a instrumentação num patch direto sobre a revisão oficial ou
equivalente, evitando cadeias crescentes de patches.

## Contexto de compilação e índice

Capturar invocações efetivamente executadas em recorte representativo.
Inspecionar Makefiles, configurações, hbmk2, Harbour, C e linker conforme
pertinência. Considerar diretório, arquivos de resposta, ambiente relevante,
defines, ordem de includes, regras embutidas, geração, produtos, objetos,
bibliotecas e parâmetros de linkedição. Identificar como categorias distintas
build capturado, reprodução experimental, invocação direta, configuração
incompleta e desconhecida. Inspecionar configurações antes de executar.
Não exportar segredos, ambiente irrelevante ou caminhos privados.

Representar projeto, unidade, documento e revisão, perfil, receita, geração,
símbolo, declaração, referência, dependência, produto, objeto, biblioteca,
contexto de link, provedor, diagnóstico e proveniência. Separar IDs nativos
dos IDs do índice. Suportar múltiplos perfis, história explícita, leitura
atual revalidada, coerência entre gerações, integridade referencial,
idempotência, transações e rejeição de coletas atrasadas.

## Relações e atualização

Catalogar rotinas públicas e privadas, STATICs por unidade, externos,
chamadas diretas, tomadas de referência, inversas e recursão. Expor candidatos
ambíguos e desconhecidos, distinguindo destino intramódulo comprovado,
símbolo externo, candidato, selecionado, dependência de execução e evidência
insuficiente. Preservar a proveniência de declaração e uso. Reutilizar
observações nativas do 13 e 18B.

Validar mudanças de PRG e CH compartilhado, sombreamento de include, defines,
ordem de includes, C e seus headers, objetos, bibliotecas, ordem de link,
inclusão e remoção de unidade, declaração pública e troca de perfil.
Separar fatos locais, relações de projeto, observações de objeto e link.
Evitar recompilar independentes, usar invalidação conservadora quando
necessário e preservar história após alterações.

## Harbour/C e classes

Integrar as provas do 15 ligando chamada PRG, símbolo nativo, slot, C gerado,
HB_FUNC, declaração, wrapper, objeto, relocação, biblioteca, candidatos e
provedor selecionado. Cobrir gc0 e gc3 com controles próprios. Distinguir C
gerado, nativo e embutido quando comprovado, e chamadas internas do wrapper.
Recolher alert.prg, hb_ColorIndex e hb_gtAlert e casos independentes.
Considerar GCC, Clang, DWARF, ELF, utilitários de objeto e mapas de linker
conforme disponibilidade e sem dependências desnecessárias.

Integrar evidências do 14 para classe, método, implementação, identificador
composto, seletor, envio, instalação, referência e proveniência PRG/CH.
Separar declaração, envio, função, instalação, destino possível e destino
demonstrado. Registrar receptor ou classe desconhecidos. Examinar tgetlist.prg
e outros casos reais. Não inferir despacho por nome.

## Consulta, escala e validação

Oferecer CLI JSON econômica, com resumo, paginação explícita, totais observados,
metadados comuns, IDs opacos, detalhes e proveniência sob demanda. Consultar
declarações, usos, módulos, chamadas recebidas e originadas, candidatos,
seleção por build, linguagem de destino, dependências, impacto, atualidade
e motivos de abstenção. Informar cobertura, história, candidatos e limites.

Escalar progressivamente para dezenas de unidades reais representativas,
com PRGs simples e complexos, STATICs, classes, blocos, CH compartilhados,
C e externos. Medir tentativas, aceitação, recusas, diagnósticos, cobertura,
falsos vínculos e abstenções, tempos de preparação, coleta, importação,
atualização e consulta, percentis quando sustentados, volume de eventos,
banco, histórico, tamanho de respostas e memória quando mensurável.
Investigar gargalos sem extrapolar para o Core inteiro.

Executar gabaritos independentes e regressão do 18B. Exercitar duas unidades
ligadas, STATICs homônimas, múltiplos candidatos, externos desconhecidos,
referência sem chamada, recursão cruzada, HB_FUNC, mesmo objeto ligado a
provedores distintos, troca de ordem de bibliotecas, CH compartilhado,
sombreamento, alteração pública, remoção, perfis, envio dinâmico inconclusivo,
compilação inválida, transporte inconsistente ou truncado, interrupção,
coleta atrasada, novo processo, história, duas áreas limpas e casos reservados.
Comparar oficial e instrumentado desligado e ligado. Registrar capacidades
demonstradas, parciais, inconclusivas e ausentes, sem aceitar falsos vínculos.

## Operação e entrega

Manter PLAN.md, PROGRESS.md, DECISIONS.md e SPEC.md atualizados por etapa.
Entregar esta especificação idêntica em SPEC.md, arquitetura, contrato, README,
relatório, código, patch, CLI, testes, fixtures, gabaritos, reprodutor,
evidências auditáveis, medições e exemplos. Incluir procedimento copiável
de preparação, indexação, consulta, atualização e limpeza. Relatar as
decisões, capacidades, aceitação, regressão, paridade, escala, gargalos,
exemplos, limites, uso pelo Codex, próximos passos, commits, links permanentes
e SHA publicado confirmado.

Usar o checkout existente, conferir base, remotos, AGENTS.md aplicáveis,
inventário, ignorados e staging antes e depois. Preservar mudanças alheias,
histórico, fontes Core e headers. Não usar clones, worktrees, exportação ou
cópia completa da árvore, laboratórios ocultos, reset destrutivo, clean,
rebase, stash, instalação global ou aplicações do usuário. Manter artefatos
em áreas privadas em /tmp com limpeza em erro e sinal. Materializar apenas
arquivos indispensáveis. Os únicos caminhos versionáveis são este arquivo e
o diretório do Marco 19. Não alterar AGENTS.md.

Fazer múltiplos commits lógicos com staging explícito e revisão de cmp,
diff staged e diff completo contra a base. Incluir SPIKE-MAIN.md. Publicar
com push normal apenas o novo branch no fork diegopego/harbour-core,
depois verificar destino e SHA remoto. Preservar branches, tags e upstream.

Avançar autonomamente pelas etapas, priorizando build e índice, relações
Harbour, invalidação, Harbour/C, classes, escala e consolidação. Registrar
bloqueios, concluir as frentes independentes. Fora do escopo estão
indexação integral, VM, macrocompilação completa ou universal, refatoração
automática, MCP, editores, embeddings, comparações com grep/regex, avaliações
de modelos, publicação upstream e Marco 20.
