# HBCI · Ciclo 6 · Proveniência

Base aprovada: `dd77991884c44cfd1f090d6fbaae198c48328665`.

## Ciclo 6 · 46-50-provenance

Pergunta central — podemos reproduzir uma correlação fonte–VM e detectar quando deixou de ser válida?

46. Reproduza o candidato 0.5.0 antes de mudar a especificação raiz. O reprodutor 41–45 compara SPIKE-MAIN.md com SPEC.md e all abrange sete suítes herdadas. Crie uma entrada cumulativa que valide a especificação de cada ciclo contra sua própria referência versionada e execute também os ensaios 41–45. Demonstre que trocar o documento ativo não quebra o histórico e que adulterar uma especificação é detectado. Não finja preservar uma validação simplesmente removendo-a.

47. Versione os eventos da VM privada com sessão, sequência, identidade de envio, artefato e finalização. Preserve seleção, frame e corpo como fatos distintos. Injete perda, duplicação, reordenação e mistura de sessões em cópias de eventos. Exija diagnóstico e recusa da cadeia completa. Compare com os três envios e três rotas HRB anteriores.

48. Acompanhe posições em blocos embutidos, aninhados e otimizados. Compare emissão e P-code final com slot repetido em duas chamadas da mesma linha. Se uma instrução desaparecer, reporte o último fato válido. Valide posição relativa ao bloco e ao produto.

49. Relacione PRG, .ch, expansão, C gerado e provedor nativo em HBP híbrido e receitas Make. Teste gc0–gc3, C embutido, mudança na ordem de archives e ausência de DWARF. Diferencie seleção no link, origem C demonstrada e execução. Não exija interpretação de P-code em modos sem esse caminho.

50. Exponha percurso por coordenada e ID, com JSON versionado, paginação e diagnóstico de perfil divergente. Demonstre o caso reservado, duas sessões e um índice obsoleto. Separe o teste roteirizado de uma tarefa de descoberta pela CLI instalada, sem fornecer o comando ao solucionador. Se a independência não puder ser demonstrada, declare o limite. Registre migração e reversão.

Aplicam-se as regras de evidência e o aceite comum do PLANO-HBCI-2.md.
