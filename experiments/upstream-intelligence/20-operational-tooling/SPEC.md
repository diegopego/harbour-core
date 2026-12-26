Diego autoriza a execução integral do MARCO 20
do projeto de inteligência de código para Harbour Core.

# MARCO 20
# Disponibilização operacional da ferramenta para o Codex

Configuração declarada pelo operador:

- GPT-6.2 Sol
- Reasoning effort Medium
- Speed Standard
- Sem subagentes

O Marco 19 foi revisado e aprovado como base experimental.

Commit publicado:

377ca774ee622113d39882cb7e298a3ce5a40b97

Branch de origem:

experiment/upstream-19-project-intelligence

Novo branch:

experiment/upstream-20-operational-tooling

Novo diretório:

experiments/upstream-intelligence/20-operational-tooling/

Leia as instruções AGENTS.md aplicáveis, se existirem.

Leia o SPIKE-MAIN.md atual como contexto histórico.

Leia a arquitetura, contrato, decisões, implementação,
testes, resultados e relatório do Marco 19.

Consulte os marcos anteriores quando tecnicamente
necessário.

# 1. Mudança de objetivo

A investigação já demonstrou capacidades semânticas
intramódulo, relações entre unidades, integração
Harbour/C, contextos de build e atualização incremental.

O objetivo agora é transformar essas capacidades em
uma ferramenta experimental utilizável pelo Codex
durante sessões normais de desenvolvimento.

Quero uma primeira versão operacional integrada,
instalável em ambiente de usuário, consultável,
documentada, reproduzível e independente da presença
dos experimentos dentro do checkout analisado.

Não considero suficiente produzir outro relatório
demonstrando capacidades isoladas.

Entregue uma ferramenta que possa ser efetivamente
preparada e utilizada pelo operador.

Nome provisório sugerido:

hbci

Harbour Code Intelligence.

Você pode propor e justificar outro nome se houver
conflito técnico concreto.

# 2. Autorização e autonomia

Diego autoriza atualizar autonomamente SPIKE-MAIN.md
na raiz para representar toda esta missão.

Inclua essa atualização no histórico de commits.

Prepare:

- SPEC.md
- PLAN.md
- PROGRESS.md
- DECISIONS.md

Mantenha progresso persistente durante a missão.

Organize internamente as etapas, realize múltiplos
commits lógicos, investigue problemas, implemente
correções e prossiga sem solicitar aprovação entre
etapas autorizadas.

Preserve continuidade após compactação de contexto.

Não encerre após apresentar planejamento ou após
a primeira capacidade funcional.

Caso uma frente permaneça tecnicamente bloqueada,
documente a limitação e continue as demais.

# 3. Restrições arquiteturais

O compilador oficial do Harbour permanece como
autoridade semântica.

Não reutilize a AST exploratória anterior.

Não crie implementações paralelas de:

- Lexer.
- Pré-processador.
- Gramática.
- Pilha de reduções.
- Resolução semântica.
- Escopos.
- Linker.
- Máquina virtual.
- Compilador C.

Utilize observação dos componentes oficiais e
evidências estruturadas produzidas pelas toolchains.

Python permanece autorizado para automação,
persistência, processamento de dados estruturados,
orquestração, instalação e consultas.

Não estabeleça destinos conclusivos apenas por
grafia, proximidade ou heurística.

Preserve a distinção entre ocorrência física,
vínculo semântico, emissão, seleção de linkedição
e comportamento de execução.

Preserve as capacidades e controles relevantes
dos Marcos 18B e 19.

# 4. Auditoria de operacionalização

Antes de implementar, examine criticamente:

- Dependências entre experimentos anteriores.
- Dependências relativas ao checkout.
- Caminhos absolutos e caminhos temporários.
- Dependência da revisão oficial utilizada.
- Construção do observador.
- Formato de transporte.
- Persistência e migração do SQLite.
- Captura dos perfis de compilação.
- Atualização incremental.
- Ciclo de vida dos artefatos.
- Interface de consultas.
- Tratamento de erros.
- Custos de preparação e utilização.

Identifique o que precisa ser consolidado, separado,
reescrito, preservado ou descartado.

Evite novas cadeias de patches dependentes de
experimentações anteriores.

A ferramenta operacional deverá possuir todos os
componentes necessários ao seu funcionamento ou
dependências externas explícitas e verificáveis.

Testes históricos podem reutilizar material anterior
por referência quando adequado.

O funcionamento normal da ferramenta não deverá
exigir executar os marcos anteriores.

# 5. Separação entre ferramenta e projeto

Implemente uma arquitetura que diferencie:

- Código e instalação da ferramenta.
- Compilador observador.
- Projeto analisado.
- Configuração de projeto.
- Índice e gerações.
- Cache.
- Artefatos temporários.
- Evidências opcionais de build.

A ferramenta deve aceitar explicitamente o diretório
do projeto analisado.

Evite dependência estrutural da pasta experiments/
do repositório alvo.

Demonstre que uma instalação preparada consegue
consultar um conjunto de fontes localizado fora
do diretório da própria ferramenta e sem acesso
operacional aos módulos Python dos spikes anteriores.

Demonstre essa separação com fontes por referência
e fixtures externas independentes.

Não copie o repositório completo para realizar o teste.

Considere utilização em outro branch do mesmo
repositório sem exigir que aquele branch contenha
os experimentos.

Trate corretamente mudança de HEAD, alterações
locais e diferenças entre versões dos fontes
e do compilador observador.

Não presuma compatibilidade entre revisões arbitrárias.

Identifique a revisão de compilador suportada,
as condições de compatibilidade e o comportamento
seguro quando houver divergência.

# 6. Instalação de usuário

Entregue um procedimento de instalação local,
reproduzível e reversível.

Priorize Linux x86-64 e GCC, ambiente já demonstrado.

Não introduza dependências desnecessárias.

Considere:

- Prefixo configurável.
- Instalação sem privilégios administrativos.
- Verificação de ferramentas necessárias.
- Verificação de versões.
- Construção do compilador instrumentado.
- Cache dos produtos reutilizáveis.
- Instalação da CLI.
- Atualização da instalação.
- Desinstalação segura.
- Separação entre dados de projetos distintos.

Implemente e teste o instalador em prefixo privado
temporário dentro de /tmp.

Não instale permanentemente no ambiente de Diego
nesta missão.

Não altere PATH, arquivos de inicialização do shell,
configurações globais ou ferramentas existentes.

Não instale pacotes globalmente.

Documente os comandos exatos para instalação real
posterior pelo operador.

A instalação deve possibilitar descobrir falhas
de dependências antes de iniciar uma indexação longa.

# 7. Interface CLI unificada

Evolua as interfaces do Marco 19 para uma CLI
coerente e utilizável pelo Codex.

Evite exigir caminhos internos, conhecimento da
estrutura SQLite ou localização manual dos
componentes experimentais.

Disponibilize capacidades equivalentes a:

hbci --help
hbci version
hbci doctor
hbci init
hbci index
hbci update
hbci status
hbci definition
hbci references
hbci symbols
hbci functions
hbci callers
hbci callees
hbci captures
hbci messages
hbci classes
hbci dependencies
hbci impact
hbci builds
hbci explain

A sintaxe exata pode ser aprimorada conforme
decisão técnica documentada.

Permita consultas por:

- Arquivo e posição.
- Nome.
- Identidade opaca.
- Unidade.
- Perfil de compilação.
- Snapshot.
- Contexto de build.

Quando a consulta for ambígua, apresente opções
identificáveis e meios de refinamento.

Não selecione silenciosamente uma implementação
quando houver múltiplas possibilidades.

Disponibilize ajuda específica por comando e
exemplos copiáveis.

Padronize códigos de saída e mensagens de erro.

Mantenha formato estruturado JSON adequado ao
consumo pelo Codex.

Considere saída legível para humanos quando isso
não complicar a interface.

# 8. Contrato de resposta orientado à IA

Revise os resultados do Marco 19 em que uma chamada
aparece como external_unresolved na camada Harbour
e possui uma implementação C confirmada pelo linker.

Preserve as evidências individuais de cada fase,
mas ofereça uma conclusão consolidada que evite
interpretações contraditórias pelo consumidor.

Diferencie explicitamente:

- Declaração comprovada.
- Destino local comprovado.
- Implementação externa candidata.
- Múltiplas implementações candidatas.
- Implementação selecionada pelo linker.
- Implementação C comprovada.
- Resolução dependente de execução.
- Origem incompleta.
- Informação desconhecida.
- Índice desatualizado.
- Cobertura parcial.
- Histórico explícito.

Não confunda seleção na linkedição com execução
observada.

Uma inversa vazia nunca deve afirmar ausência
global de utilização.

Um arquivo recusado deve impedir declarações
indevidas de cobertura completa do projeto.

A resposta padrão deverá ser compacta.

Disponibilize:

- Resumo.
- Metadados compartilhados.
- Campos opcionais.
- Paginação.
- Limite configurável.
- Contagem observada.
- Continuação.
- Proveniência sob demanda.
- Explicação de abstenções.

Não exija que o Codex leia registros brutos de
eventos para responder consultas comuns.

Evite repetição excessiva de hashes, caminhos,
receitas e objetos de proprietário.

Meça o tamanho das respostas antes e depois
das modificações.

# 9. Descoberta e configuração do projeto

Implemente uma estratégia operacional para preparar
o índice de um checkout Harbour Core.

Evite exigir manutenção manual de uma lista
extensa de arquivos como scale.json.

Investigue descoberta de unidades por:

- Informações oficiais de build.
- Estrutura e configuração do projeto.
- Receitas de compilação capturadas.
- Seleção explícita de diretórios ou módulos.

Diferencie unidades descobertas, elegíveis,
selecionadas, coletadas, recusadas e excluídas.

Não considere automaticamente que todo PRG
encontrado possui a mesma receita.

Preserve:

- Defines.
- Ordem de includes.
- Diretório de compilação.
- Configurações relevantes.
- Modalidade de geração.
- Dependências.
- Revisão do compilador.
- Contexto do build.

Amplie a captura real demonstrada no Marco 19.

Investigue Make e hbmk2 conforme disponibilidade.

Não apresente configuração presumida ou experimental
como receita oficial capturada.

Permita ao operador selecionar explicitamente um
perfil quando o contexto não puder ser determinado.

# 10. Indexação em escala real

O Marco 19 demonstrou 62 PRGs reais.

Amplie progressivamente a escala para o conjunto
de unidades do Harbour Core que possam ser analisadas
corretamente no ambiente suportado.

Comece por reproduzir o recorte do Marco 19.

Depois amplie para:

- Conjunto RTL elegível.
- Demais módulos relevantes do Core.
- Maior conjunto tecnicamente suportado.

Diferencie Core, ferramentas auxiliares, testes e
contribuições externas.

Não misture universos incompatíveis em um único
perfil por conveniência.

Não force sucesso artificial de compilação
removendo defines ou alterando fontes reais.

Registre:

- Total descoberto.
- Total elegível.
- Total selecionado.
- Total processado.
- Total aceito.
- Total recusado.
- Total reutilizado.
- Razões de exclusão ou falha.
- Número de símbolos.
- Número de referências.
- Número de relações.
- Cobertura observada por capacidade.

O objetivo é disponibilizar indexação abrangente
do Core no ambiente suportado.

Não declare cobertura integral sem evidência.

# 11. Desempenho e investigação de gargalos

Os resultados do Marco 19 mostraram diferenças
grandes entre a coleta mediana e as unidades
mais lentas.

Investigue especialmente:

- tbrowse.prg
- tget.prg
- listbox.prg
- tgetlist.prg
- tscalar.prg

Meça separadamente o custo do compilador oficial,
instrumentação desligada, instrumentação ligada,
transporte, validação e persistência.

Investigue, com evidências:

- Buscas lineares nas tabelas auxiliares em C.
- Tempo de associação entre tokens e descritores.
- Custo de origem e expansões do PP.
- Serialização de eventos.
- Transporte de documentos integrais.
- Construção e manutenção de índices SQLite.
- Revalidação repetida das mesmas dependências.
- Consultas que percorrem todos os registros
  para retornar uma página pequena.
- Releitura de metadados e proveniência.
- Inicialização do processo da CLI.

Utilize ferramentas de profiling disponíveis
quando apropriado.

Estabeleça linha de base antes de otimizar.

Otimize os gargalos demonstrados.

Não introduza complexidade baseada apenas em
suspeitas.

Preserve os resultados semânticos, a paridade
dos produtos do compilador e as abstenções seguras.

Apresente medições antes e depois em cargas
comparáveis.

# 12. Atualização e persistência para uso cotidiano

Demonstre o ciclo completo:

1. Instalar a ferramenta em prefixo temporário.
2. Preparar um projeto.
3. Indexar.
4. Encerrar o processo.
5. Reabrir a CLI em outro processo.
6. Consultar.
7. Alterar uma fixture ou entrada autorizada.
8. Detectar desatualização.
9. Atualizar seletivamente.
10. Consultar novamente.
11. Recuperar histórico explícito.
12. Remover a instalação de teste com segurança.

Trate:

- Edição de PRG.
- Edição de CH.
- Inclusão ou remoção de unidade.
- Mudança de perfil.
- Mudança de HEAD.
- Alteração local não commitada.
- Movimentação ou remoção de arquivo.
- Dependência compartilhada.
- Falha de compilação.
- Interrupção durante atualização.
- Atualizações concorrentes.
- Banco incompatível.
- Índice corrompido.
- Espaço de armazenamento.

Investigue retenção e descarte de gerações antigas.

Disponibilize mecanismos seguros de reconstrução
e limpeza do índice.

Nunca remova arquivos do projeto em operações
de manutenção do índice.

A limpeza deve limitar-se a artefatos pertencentes
à própria ferramenta.

# 13. Atualidade de evidências C e link

Conserve a integração demonstrada no Marco 19.

Investigue o problema de um header C novo surgir
em posição prioritária na ordem de busca.

Utilize mecanismos oficiais da toolchain, observação
das buscas ou revalidação conservadora.

Não implemente resolução paralela do pré-processador C.

Preserve a distinção entre:

- Dependências Harbour.
- Dependências C.
- Produtos intermediários.
- Objetos.
- Bibliotecas.
- Contextos de linkedição.

Uma alteração em uma camada posterior não deve
inutilizar desnecessariamente fatos válidos das
camadas anteriores.

Quando a prova de atualidade de um contexto C
ou de link não estiver disponível, abstenha-se
de apresentá-lo como atual.

# 14. Validação de tarefas reais de desenvolvimento

Prepare um conjunto de perguntas de manutenção
representativas do Harbour Core.

Utilize a própria CLI instalada para respondê-las.

Inclua, conforme cobertura:

- Localizar declaração de uma variável.
- Enumerar referências sem misturar homônimos.
- Identificar uma captura em codeblock.
- Encontrar a implementação de uma função STATIC.
- Encontrar chamadores entre módulos.
- Distinguir chamada de tomada de referência.
- Investigar uma implementação Harbour/C.
- Investigar hb_ColorIndex e hb_gtAlert.
- Consultar uma mensagem de classe.
- Avaliar dependências de um CH.
- Avaliar impacto de uma alteração.
- Identificar um destino dinâmico inconclusivo.
- Consultar uma unidade desatualizada.
- Identificar uma unidade recusada.
- Recuperar uma consulta histórica.

Inclua casos novos e reservados.

Determine gabaritos independentes.

Não utilize pilotos comparativos entre agentes,
grep ou regex.

O objetivo é avaliar se a interface consegue
responder às perguntas corretamente e com uma
quantidade de informação adequada ao Codex.

Registre comandos exatos, respostas, limitações,
tempo e volume de saída.

# 15. Integração com a utilização do Codex

Entregue um arquivo:

AGENTS-HBCI.md

Esse arquivo deverá conter instruções prontas
para futura incorporação ao AGENTS.md utilizado
por Diego.

Não altere o AGENTS.md existente.

As instruções devem orientar o Codex sobre:

- Como descobrir a instalação.
- Como verificar se o índice está disponível.
- Como verificar sua atualidade.
- Como selecionar o projeto e o perfil.
- Como atualizar o índice.
- Como consultar definições e referências.
- Como consultar chamadas e dependências.
- Como interpretar candidatos.
- Como reconhecer cobertura parcial.
- Quando solicitar detalhes adicionais.
- Quando consultar o fonte diretamente.
- Como evitar conclusões indevidas.
- Como tratar respostas vazias.
- Como agir quando a ferramenta estiver indisponível.

As instruções devem ser concisas e apropriadas
ao contexto inicial de uma sessão de programação.

Evite inserir documentação extensa no AGENTS.md.

Disponibilize documentação complementar separada
para consultas especializadas.

# 16. Validação e regressão

Preserve os testes relevantes dos Marcos 18B e 19.

Execute testes positivos, negativos, de integração
e regressão.

Inclua:

- Instalação em prefixo vazio.
- Execução fora do diretório da ferramenta.
- Projeto sem diretório experiments/.
- Ausência de dependência opcional.
- Versão incompatível.
- Perfis ambíguos.
- CLI executada em processos separados.
- Reutilização do índice.
- Alteração de documentos.
- Captura de falhas.
- Recuperação de interrupção.
- Atualização seletiva.
- Regressão semântica.
- Paridade de compilação.
- Integridade SQLite.
- Reprodutibilidade.
- Desinstalação segura.

Demonstre que a ferramenta mantém os resultados
positivos anteriores no recorte suportado.

Registre explicitamente capacidades parciais
ou ainda não demonstradas.

Não esconda casos difíceis removendo-os da bateria.

# 17. Ambiente, privacidade e Git

Utilize exclusivamente o checkout atual como
repositório de trabalho.

Confira a base publicada e os remotos.

Crie o branch:

experiment/upstream-20-operational-tooling

A partir do commit:

377ca774ee622113d39882cb7e298a3ce5a40b97

Preserve todos os experimentos anteriores,
branches, commits, arquivos locais e staging alheio.

Não utilize clones, worktrees, cópias completas
do repositório ou exportações integrais da árvore.

Utilize áreas privadas em /tmp para instalações
experimentais, builds, objetos, bancos, caches
e demais artefatos de execução.

Direcione todos os temporários controláveis para
essas áreas.

Implemente limpeza automática segura inclusive
em caso de falha ou interrupção.

Materialize somente arquivos individuais necessários
para instrumentação e fixtures de teste.

Não altere os fontes oficiais versionados do Core.

Não altere ferramentas instaladas, configurações
globais, PATH ou inicialização do shell.

Não instale permanentemente a ferramenta no
ambiente real de Diego.

Não execute aplicações do usuário.

Não publique binários, bancos, fluxos brutos
volumosos ou dados privados.

Os únicos caminhos autorizados para alterações
versionadas são:

SPIKE-MAIN.md

experiments/upstream-intelligence/20-operational-tooling/

Não modifique AGENTS.md.

# 18. Commits e publicação

Estão autorizados múltiplos commits lógicos locais.

Inclua obrigatoriamente SPIKE-MAIN.md atualizado
no histórico do novo branch.

Utilize staging explícito.

Preserve alterações staged alheias.

Ao concluir, confira:

cmp SPIKE-MAIN.md experiments/upstream-intelligence/20-operational-tooling/SPEC.md

git add -- SPIKE-MAIN.md experiments/upstream-intelligence/20-operational-tooling/

git diff --cached --stat -- SPIKE-MAIN.md experiments/upstream-intelligence/20-operational-tooling/

git diff --cached --check -- SPIKE-MAIN.md experiments/upstream-intelligence/20-operational-tooling/

Revise o diff completo do marco contra sua base.

Realize os commits necessários sem criar commits
vazios ou incluir arquivos alheios.

Autorizo o push normal exclusivamente do branch:

experiment/upstream-20-operational-tooling

Para o fork:

diegopego/harbour-core

Confirme o destino efetivo antes de publicar.

Não publique tags.
Não utilize force push.
Não altere branches anteriores.
Não altere o repositório oficial.

Confirme o SHA remoto após a publicação.

# 19. Entrega

Entregue:

- SPIKE-MAIN.md atualizado.
- SPEC.md idêntico à especificação da raiz.
- PLAN.md.
- PROGRESS.md.
- DECISIONS.md.
- ARCHITECTURE.md.
- CONTRACT.md.
- README.md.
- REPORT.md.
- INSTALL.md.
- AGENTS-HBCI.md.
- Implementação consolidada.
- Instalador e procedimento de desinstalação.
- CLI.
- Testes automatizados.
- Gabaritos.
- Reprodutor.
- Evidências experimentais.
- Medições de desempenho.
- Exemplos reais de uso.

O INSTALL.md deverá conter procedimentos completos
e copiáveis para utilização posterior pelo operador.

O REPORT.md deverá apresentar:

- Resumo executivo.
- Decisões arquiteturais.
- Capacidades comprovadas.
- Capacidades parciais.
- Capacidades não demonstradas.
- Escala alcançada.
- Cobertura por capacidade.
- Resultados dos testes.
- Regressões encontradas e corrigidas.
- Medições antes e depois das otimizações.
- Gargalos restantes.
- Limitações conhecidas.
- Procedimento reproduzível.
- Avaliação de prontidão para uso cotidiano.
- Recomendações futuras.
- Histórico de commits.
- Links permanentes.
- SHA publicado.

# 20. Critério de encerramento

A missão estará operacionalmente demonstrada quando
for possível instalar a ferramenta em ambiente
temporário, apontá-la para um projeto, indexar,
consultar pelo menos duas unidades relacionadas,
atualizar após edição e continuar utilizando o
índice em processos independentes.

Esse critério mínimo não elimina as demais frentes
autorizadas.

Não amplie esta missão para MCP, embeddings,
extensões de editor, instrumentação completa da VM
ou refatoração automática.

Não realize comparações entre modelos.

Execute autonomamente toda a missão.

Não encerre após apresentar um planejamento.

Não interrompa entre etapas para solicitar
aprovações rotineiras.

Não delegue ao operador tarefas que você possa
executar com as autorizações concedidas.

Prossiga até concluir o marco ou esgotar as
possibilidades técnicas autorizadas.

Não inicie o Marco 21.

Pode iniciar.
