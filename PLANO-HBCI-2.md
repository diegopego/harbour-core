# HBCI · Plano 2 · Etapas 46–95

Base do Ciclo 6 em diegopego/harbour-core, experiment/hbci-41-45-adoption, dd77991884c44cfd1f090d6fbaae198c48328665. Preservar PLANO-HBCI.md como histórico. Cada autorização cobre cinco etapas. Este documento sozinho não autoriza execução nem push.

## Como executar

Leia AGENTS.md, experiments/upstream-intelligence/hbci/HBCI-ARCHITECTURE.md, o relatório anterior, seus resultados e a seção autorizada. Para cada ciclo use o SHA aprovado pelo operador. Confira Git e ancestralidade. Trabalhe no checkout atual, em experiment/hbci-<intervalo>-<nome> conforme os títulos abaixo. Use experiments/upstream-intelligence/<intervalo>-<nome> para SPEC.md, PROGRESS.md, DECISIONS.md, REPORT.md, reproduce.sh e evidências compactas. Atualize SPIKE-MAIN.md e inclua-o no primeiro commit com SPEC.md, e no ciclo 6 inclua também este plano. Preserve alterações alheias, sem reset, clone, worktree ou cópia integral. Artefatos em diretório privado de /tmp, remova apenas os próprios. Registre commits incrementais. Retome uma execução interrompida pelo estado Git e PROGRESS.md.

Implemente, experimente e valide cada etapa. Uma limitação demonstrada é um resultado de pesquisa. Classifique o aceite como completo no recorte, parcial ou bloqueado e continue trabalhos independentes. Nunca simule a dependência de que uma etapa precisa. Pare após a quinta etapa. Publique só o branch autorizado no fork, sem force, release ou instalação permanente. Sem rede, complete o trabalho local e informe o SHA pendente. Nunca inicie outro ciclo por conta própria.

## Regras de evidência

- Compilador oficial, PP, macrocompilador, VM e ferramentas reais de build fornecem os fatos. Sem AST exploratória do fork, gramática paralela, parser de Harbour em Python ou reconstrução textual das decisões da linguagem. Adaptadores podem transportar fatos e consultar grafos. Texto pode localizar candidatos. Ausência de prova nunca autoriza editar.
- Identifique versão, perfil, unidade, geração, origem física e expandida, artefato, sessão e cobertura quando pertinentes. Separe fato estático, relação derivada, candidato, execução observada, premissa confiada, contradição, ausência e limitação da ferramenta. Mostre o primeiro elo faltante e preserve os posteriores.
- Preserve a proposta de Diego. Analisabilidade gradual, tipos explícitos, contratos e fronteiras de confiança são opcionais. Nenhuma inferência de declarações ou assinaturas. Verificar expressões e rastrear valores continua necessário. Sem ativação, preserve fontes, identificadores, PP, diagnósticos, semântica, produtos e compatibilidade. Teste essa propriedade e meça custo. Sintaxe experimental apenas em instrumentação local do compilador oficial após demonstrar a necessidade. Nada de alterações permanentes no compilador distribuído.
- Indexação nunca deve executar a aplicação. Execução só para fixtures sintéticas revisadas, em ambiente autorizado e isolado, sem rede, segredos ou dados reais. Limites de recursos não garantem isolamento. Se faltar isolamento necessário, registre a limitação e siga com análise estática.

## Aceite comum aos dez ciclos

Para cada etapa fixe antes do teste uma pergunta, gabarito independente, controle negativo, perfil e limite da conclusão. Use exemplos reais do Core, contrib, utils ou extras, mais fixtures mínimas para isolar o mecanismo. Reserve ao menos um caso inédito por ciclo. Registre falhas iniciais. Cada item numerado abaixo define o experimento e o resultado exigido. Disponibilize a capacidade pela interface pública quando aplicável, documente o comando e confira a resposta instalada em processo novo.

Ao fechar cada ciclo rode regressão cumulativa e testes novos, separando primeira execução e reaproveitamento. Preserve as 18 receitas, Core 112, RTL 74, PP, semântica, link, VM, HRB, compatibilidade, armazenamento, distribuição, adoção e recuperação. Mantenha denominadores e motivos por perfil. O lote de 74 descritores contrib e o universo anterior de 301 não são intercambiáveis. Compare apenas cargas iguais. Registre p50/p95 com número de amostras suficiente ou publique as amostras, memória, disco e tamanho das respostas. Não invente custos do modelo.

Entregue relatório com cinco linhas de aceite, decisão técnica, limitações, falhas, comandos reproduzíveis, matriz por perfil, mudanças de protocolo e dívida priorizada. Atualize três guias cumulativos com exemplos testados da mesma tarefa por prompt do Codex, CLI e cliente Harbour quando disponível. Registre o que pode ser usado hoje. Informe SHAs local e remoto separadamente na resposta final.

## Ciclo 6 · 46-50-provenance

Pergunta central — podemos reproduzir uma correlação fonte–VM e detectar quando deixou de ser válida?

46. Reproduza o candidato 0.5.0 antes de mudar a especificação raiz. O reprodutor 41–45 compara SPIKE-MAIN.md com SPEC.md e all abrange sete suítes herdadas. Crie uma entrada cumulativa que valide a especificação de cada ciclo contra sua própria referência versionada e execute também os ensaios 41–45. Demonstre que trocar o documento ativo não quebra o histórico e que adulterar uma especificação é detectado. Não finja preservar uma validação simplesmente removendo-a.

47. Versione os eventos da VM privada com sessão, sequência, identidade de envio, artefato e finalização. Preserve seleção, frame e corpo como fatos distintos. Injete perda, duplicação, reordenação e mistura de sessões em cópias de eventos. Exija diagnóstico e recusa da cadeia completa. Compare com os três envios e três rotas HRB anteriores.

48. Acompanhe posições em blocos embutidos, aninhados e otimizados. Compare emissão e P-code final com slot repetido em duas chamadas da mesma linha. Se uma instrução desaparecer, reporte o último fato válido. Valide posição relativa ao bloco e ao produto.

49. Relacione PRG, .ch, expansão, C gerado e provedor nativo em HBP híbrido e receitas Make. Teste gc0–gc3, C embutido, mudança na ordem de archives e ausência de DWARF. Diferencie seleção no link, origem C demonstrada e execução. Não exija interpretação de P-code em modos sem esse caminho.

50. Exponha percurso por coordenada e ID, com JSON versionado, paginação e diagnóstico de perfil divergente. Demonstre o caso reservado, duas sessões e um índice obsoleto. Separe o teste roteirizado de uma tarefa de descoberta pela CLI instalada, sem fornecer o comando ao solucionador. Se a independência não puder ser demonstrada, declare o limite. Registre migração e reversão.

## Ciclo 7 · 51-55-calls

51. Identifique chamada e função por unidade, escopo, perfil e geração. Separe homônimas STATIC em dois PRGs e nomes públicos iguais.
52. Construa relações diretas e reversas. Compare símbolo externo sem provedor, um provedor e dois em ordens distintas. Só promova a seleção com evidência do build.
53. Cubra referência a função, callback e bloco passado como argumento. Diferencie criação, passagem e invocação efetiva. Inclua referência nunca chamada.
54. Percorra recursão direta, mútua e dependências compartilhadas. Demonstre término, caminho mínimo explicável, paginação sem perdas e truncamento sinalizado.
55. Entregue chamadores e impacto no Core e numa aplicação PRG/CH. Compare antes e depois de mover uma função. Crie cliente mínimo em Harbour consumindo JSON versionado por processo, com argumentos seguros, erros e paginação. Compare IDs com a CLI.

## Ciclo 8 · 56-60-values

56. Associe argumentos posicionais, omitidos, NIL explícito, parâmetros extras e variádicos aos formais segundo eventos oficiais. Preserve a diferença entre omissão e valor.
57. Ligue definições a usos em atribuições, ramos, laços e retornos antecipados. Mostre múltiplas origens e escrita que elimina a anterior.
58. Modele resumos por função, retorno e consumidor. Separe duas chamadas com argumentos diferentes, inclusive em recursão limitada. Exiba dependências incompletas.
59. Execute o gabarito Main → MyFunc → MyFunc1 em três PRGs com b, a e x locais explícitos. Confira 1, 2 e 22 na execução. Exija percurso estático argumentado até o consumidor, sem exigir cálculo constante. Repita com x ambíguo e retorno alternativo.
60. Exponha fluxo reverso e direto na CLI e no cliente. Altere só a folha e confira invalidação, histórico e equivalência com coleta limpa. Nenhuma assinatura inferida.

## Ciclo 9 · 61-65-effects

61. Compare argumento por valor e @referência, duas referências ao mesmo destino e escrita indireta. Identifique o que o chamador pode observar.
62. Teste arrays, hashes e objetos compartilhados. Separe troca de referência de mutação do conteúdo e marque alias desconhecido.
63. Diferencie LOCAL, STATIC, FIELD, MEMVAR, PRIVATE e PUBLIC. Exercite sombreamento, chamada aninhada, alias de banco e restauração da área em fixtures descartáveis.
64. Compare bloco convencional, estendido, aninhado, destacado e macro textual. Preserve o controle 40→45→50, o erro NVALUE e duas instâncias independentes.
65. Publique efeitos de leitura, escrita, escape e estado externo por caminho. Um provedor desconhecido não pode ser classificado como puro. Teste propagação entre PRGs.

## Ciclo 10 · 66-70-dispatch

66. Identifique criação da classe, declaração e implementação em PP e perfis C53 distintos. Verifique HBGetList_ReadModal e origem composta.
67. Separe receptor, seletor, classe provedora, frame e corpo em SELF, SUPER, INLINE e herança múltipla. Preserve o controle MIDDLE:RESULT com corpo de Parent.
68. Compare seletor literal, calculado e desconhecido. Verifique 105 candidatos e limites de paginação. Uma execução não elimina os demais candidatos.
69. Investigue registro, colisão e descarga de HRB com fontes físicas e virtuais. Diferencie disponibilidade pública e estado interno. Exercite sessões isoladas e rejeite atribuição cruzada.
70. Integre despacho e fluxo numa consulta de impacto. Teste substituição de implementação sem mudança de seletor e compare histórico, clientes e perfil reservado.

## Ciclo 11 · 71-75-refactor

71. Gere proposta de rename local por vínculo físico comprovado. Gabarito cColorNorm em Alert, preservando hb_Alert, comentários, strings e homônimos. Confira posições em bytes.
72. Detecte colisão de nomes, captura e alteração de escopo. Recuse origens compostas não editáveis e perfis ausentes. Nenhuma substituição global.
73. Experimente função STATIC com chamadas e referências. Exija lista de arquivos, hash anterior, alterações previstas e justificativa por ocorrência. Teste arquivo alterado depois da proposta.
74. Exercite .ch compartilhado, regras encadeadas, redefinição e remoção de macros, includes e perfis condicionais. Recuse edição se algum consumidor necessário estiver fora da análise.
75. Aplique somente em fixtures descartáveis. Recompile, reindexe, compare relações normalizadas e comportamento observado. Injete falha e verifique reversão byte a byte. Entregue prévia revisável para código real.

## Ciclo 12 · 76-80-diagnostics

76. Classifique dependência dinâmica, falta de instrumentação, perfil incompleto e conflito. O diagnóstico deve indicar origem e ação possível. Evite culpar o programa por limitação do analisador.
77. Implemente auditoria externa opcional com IDs estáveis por regra e ocorrência. Verifique mudança apenas de linha e duas ocorrências iguais.
78. Modele migração incremental. Corrigir uma violação não autoriza introduzir outra. Detecte referência desatualizada, troca de perfil e alterações em CH.
79. Experimente níveis desligado, auditoria, aviso e bloqueio para regras selecionadas. Separe falha de política de impossibilidade de certificar. Compare produtos e diagnósticos com a referência.
80. Demonstre migração de um projeto misto sem exigir mudanças no legado desativado. Documente ativação, reversão, exceções e custo. Decida se há evidência suficiente para investigar flag nativo.

## Ciclo 13 · 81-85-trust

81. Prototipe autorização por PRG físico usando manifesto externo. Tente propagação por .ch, macro e cliente. Nenhuma concessão implícita.
82. Encapsule acesso dinâmico a campo e criação de HRB. Registre identidade do provedor, assinatura explícita e premissas. Recuse fronteira sem interface suficiente.
83. Diferencie garantia comprovada, checada em execução e assumida. Valide entrada inválida e declaração falsa deliberada. Rastreie confiança transitiva sem conceder autorização ao cliente.
84. Teste escape por bloco, @referência, PRIVATE e área de trabalho. Uma declaração de retorno isolada não encerra efeitos desconhecidos.
85. Gere inventário de confiança e impacto ao revogar autorização ou mudar implementação. Avalie pragma nativo opcional somente se o manifesto demonstrar limites. Proteja identificadores e PP legados.

## Ciclo 14 · 86-90-explicit-types

86. Inventarie mecanismos existentes do Harbour, flags e declarações reconhecidas pelo compilador. Construa matriz de comportamento atual antes de propor extensões.
87. Vincule tipos explicitamente declarados a parâmetros, retornos, locais e membros. Ausência de declaração permanece ausência. Teste homônimos e mudanças de assinatura.
88. Verifique atribuições, expressões, chamadas, NIL, omissões e retornos por ramo conforme regras aprovadas. Onde faltar decisão, documente alternativas sem inventar semântica.
89. Compare conversão explícita verificada e asserção confiada em fronteira autorizada. Teste valor incompatível e uso fora da fronteira.
90. Refaça Main/MyFunc/MyFunc1 com interfaces declaradas. Mude o retorno da folha para string e localize a primeira violação sem reescrever contratos. Compare perfis mistos e execução legada.

## Ciclo 15 · 91-95-contracts

91. Investigue pré-condições explícitas nos limites de chamada. Teste argumento inválido, efeito colateral e avaliação única.
92. Modele pós-condições para retorno normal, múltiplos retornos, erro e estado anterior. Diferencie verificação executada e prova estática.
93. Experimente invariantes de objeto com construção, mutação, herança e reentrada. Registre momentos válidos de observação e conflitos de substituição.
94. Confronte efeitos declarados e observados envolvendo referências, callbacks, banco e código dinâmico. Efeito não visto não equivale a ausência comprovada.
95. Faça instalação limpa e validação de ponta a ponta em projeto reservado, legado e opt-in. Entregue matriz por público, custos, riscos, reversão e três guias completos com tarefas equivalentes por Codex, CLI e Harbour. Separe funcionalidades utilizáveis, experimentos e decisões abertas. Pare para revisão.

## Autorização reutilizável

Preencha somente o ciclo e a base depois da revisão anterior. Cole como mensagem de execução.

> Diego autoriza executar integralmente o Ciclo [N] do PLANO-HBCI-2.md a partir de [SHA aprovado]. Leia as regras comuns e os cinco aceites. Trabalhe no checkout atual, sem subagentes. Implemente, valide, faça commits e publique somente o branch experimental desse ciclo em diegopego/harbour-core. Não encerre no planejamento. Termine com relatório e SHA remoto verificado. Não inicie o ciclo seguinte.
