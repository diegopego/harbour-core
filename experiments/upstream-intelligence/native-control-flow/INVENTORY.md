# N8 · Autoridade e limites

Ler também [S4](../s4-archive-evidence/INVENTORY.md), [decisões](DECISIONS.md)
e [controle](../hbci/AUTHORITY.md). Confiança local em checkout,
fontes, prefixo, ambiente Linux x86-64 e ferramentas revisados e
estáveis. Não admitir receitas ou estado de terceiros.

|Elo|Fato e consumidor|Recusa ou lacuna|
|---|---|---|
|Git, install, build e integrity|Compilador 4b1fbdf964b8520ccd3a03d710512e50df682f53, overlay em diretório privado e comparação de tabelas Bison. Referência externa da instalação 0.19.0|Troca de executável, ABI ou pacote exige nova verificação. A referência precisa de proteção independente|
|flow.recipe, hbmk.profile/inspect/reviewed, coordinator.invoke, hbmk.replay|HBP local revisado, enumeração de entradas para veto, evento de plano 1 da tarefa integrada com opções e PRGs. Apenas um módulo por replay|Mesmas restrições de arquivos automáticos, dependências HBC e opções S3. Não usa as funções de leitura de console nem certifica construção ou link|
|live.recipe e command|Sem HBP usa opções individuais explícitas. make.py mede o alvo oficial com wrapper de argv apenas no laboratório|Sem descoberta automática da receita. Sem alegação de equivalência geral com Make|
|flow.collect, live.invoke, decode ABI 16, freshness|Binários conferidos. Oficial, desligado e duas coletas ligadas. Exige sucesso, igualdade de produtos, entradas e buscas negativas revalidadas, módulo e configuração efetivos, F1 repetido byte a byte|A igualdade de C, PPO e PPT veta divergência, não decide semântica. Sem cache persistente. Alteração simultânea coordenada ou restaurada durante a operação não coberta|
|hbmain.c, hbdead.c, hbpcode.c, observer.c via compiler.patch|F1 privado por processo, mesmo PHB_HFUNC, ordinal do percurso, tamanho e fase. hb_compLinePush guarda módulo PP no frame e PC, hbci_flow_node verifica número da marca e up17_owner_end descarta registros|Apenas linha lógica, sem coluna ou garantia de grafia física. Deslocamento sem coincidência pode perder origem. Números de linha limitados à marca nativa. A linha de contexto de um bloco não identifica a posição de criação|
|hb_compCodeTraceMarkDead e seus handlers|N identifica visita, E o pedido do handler, A para AddJump, N para NextPos. T em fim de procedimento ou bloco, X em limites de sequência, D confirma fim do percurso e Z fecha quadro|A ordem da fila não é fluxo. Tamanho do buffer como sentinela não cria aresta. X corta todos os pedidos daquele ponto, inclusive auxiliares de geração C. Eventos brutos em details não são decisões de execução|
|flow.read_graphs e blocks|Verifica fase, entrada, unicidade, destinos, fechamento e cobertura dos pontos. Inicia bloco em entrada, marca, junção, fronteira ou destino de bifurcação. Contrai somente cadeias de um sucessor e uma entrada. Mantém multiplicidade|A cadeia pode conter um salto incondicional. Pontos sem marca não herdam linha por proximidade. Buffers curtos sem percurso não têm entrada consultável. Um escopo omitido pelo compilador não entra no denominador|
|flow.query, cli e flow-client|hbci.flow 1. Geração por SHA-256 do contrato, perfil, receita, ABI, dependências, ausências, canal e hashes dos produtos. IDs locais truncados a 128 bits. Busca inversa com conjunto de visitados|Não reutilizar coordenadas entre fases ou gerações. Colisão de hash assumida desprezível. Sem ligação certificada a uma expressão de N3 ou chamada de N4|
|archive_wire, product_guard, clientes|archive-decimal/1 para página singular de archive v4, verificações integrais nas duas direções|Sem mudança no ELF ou seleção, sem recuperar bits perdidos. Não usar para outras páginas|

## Matriz de interpretação

|Pergunta|Resposta máxima|
|---|---|
|Um braço PP está no programa?|Marcas e entradas da configuração ativa. Sem inventariar ramos excluídos|
|Qual o caminho estrutural?|Propostas nativas normais da primeira fase, com entrada, saída e cortes|
|É possível executar a combinação?|Somente possibilidade conservadora, supondo conclusão normal de cada operação. Não há satisfatibilidade|
|O que aconteceu de fato?|Sem execução nem rastreio do aplicativo|
|Uma marca sumiu?|Diferença observada entre percursos. Sem atribuir motivo ou impossibilidade de execução|
|O que ocorre em RECOVER ou ALWAYS?|Fronteira. Não seguir a fila como fluxo normal nem certificar semântica de exceções|
|O corpo do bloco roda agora?|Escopo à parte, sem ligação de execução ao criador|
|Quem é o alvo de chamada?|Fora da consulta. Permanecem os contratos e limites de S2–S4|

Revisados os 17 grupos de rules.json e consumidores congelados.
Laboratório externo sem entrada no pacote. history.sh monta em leitura
a base S4 com o índice correspondente. reproduce.sh executa também a
suíte isolada S4 contra o prefixo novo. check.py, graphs.py e census.py
leem páginas, parity.py mede bytes, profiles.py compara dois percursos,
wire e decimal testam transportes. Nenhum deles fornece respostas à CLI.
