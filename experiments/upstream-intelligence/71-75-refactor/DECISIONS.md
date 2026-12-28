# Decisões de Diego

Base experiment/hbci-66-70-dispatch em bfaf8eda91281200baa729affd0717355e7798b9 confirmada no fork. Destino exclusivo experiment/hbci-71-75-refactor. Diego informou Astra Light no ciclo 10 e GPT-6.3 Astra Light Standard neste ciclo, sem verificação independente. Histórico preservado.

Manter A e leitura nativa seletiva. Faltam paridade em ramos e correspondência geral entre fonte e produto para substituir A ou editar por eventos da VM. Reconsiderar com cobertura diferencial e custos equivalentes. Revisão humana no Core, escrita só em fixtures privadas. Sem inferência de assinaturas ou alteração do compilador distribuído.

Importação por git archive do objeto indicado em AGENTS.md em diretório vazio. 24 Markdown, manifest.jsonl e _audit/cobertura.tsv. Links internos relativos mantidos e links externos apontam à base oficial, sem copiar destinos. Referências a validar.py e _audit/base.py exigem consulta via git show na revisão do mapa. Ambos omitidos. Nenhum histórico integrado.

## Correspondência e limites da prova

O compilador observado por A fornece declaration, reference, capture, scope e invocation. A distinção entre tomada e chamada vem de kind. O PP fornece incomplete_origins, pp_calls, rule_timeline e origin_graph. Confira hbci_runtime/{observer.c,transport.py,schema.sql,queries.py} e include/hbpcode.h para a numeração HB_P_MACRO*. A inspeção de frames nativos disponíveis é um veto conservador. Não demonstra ausência de código dinâmico. Não usamos eventos específicos de dispatch.py para selecionar bytes.

No ensaio fechado, a correspondência de cada declaração usa arquivo, linha, intervalo projetado e categoria. Para projetar cada limite somamos os deltas das substituições anteriores cujo fim não ultrapassa o limite. Identificamos o dono e cada destino local pelo sítio correspondente. Mantemos os nomes externos e a conclusão do compilador. Mudamos só a grafia esperada da declaração de interesse. Comparamos o multiconjunto de declarações, visibilidades, acessos, donos, destinos, chamadas e referências, incluindo posições de usos não editados. Uma contagem igual ou ID nativo repetido seria insuficiente. A relação cobre as consultas integrais das fixtures. Não cobre expressões eliminadas, escapes nem fluxos arbitrários.

O ensaio de escrita usa diretório privado de um escritor. Consulta novamente o mesmo seletor na instalação confiada e exige igualdade integral exceto tempo de composição, além de conferir hash, caminho, intervalos, texto e posição. A comparação abrange perfil, receita, snapshot e identidade. O roteiro só compila para execução os dois arquivos revisados com SHA fixado e as três trocas explícitas. Sem interface de aplicação. A remoção desta consulta ou retorno ao prefixo anterior com estado próprio reverte o experimento sem alteração de ABI ou migração.
