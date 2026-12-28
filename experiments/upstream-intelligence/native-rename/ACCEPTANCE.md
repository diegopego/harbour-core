# Critérios prévios

- Base limpa: em -w1 e -w3, distinguir AS explícito de ausência atestada,
  homônimos de donos diferentes e ID obsoleto de ID vigente. Remover o
  evento de tipo e exigir unknown. Reproduzir negativas legadas e registrar
  a primeira asserção histórica divergente por ABI.
- Aceite de produto: parâmetro formal e LOCAL em PRGs inéditos, ambos com
  homônimo em outra rotina. Testar comprimento diferente, duas ocorrências
  na linha, comentário multibyte, strings e comentários com a grafia antiga.
  Cada caso terá coordenadas em bytes registradas fora da instalação.
- Recusas: nome ocupado, mudança em PP, origem composta, captura, macro,
  tipo sem atestado e perfil divergente. Nenhuma recusa entrega diff.
- Prova: por unidade e perfil, exigir concordância integral de recompilação
  neutra. Projetar intervalos do candidato por substituições disjuntas.
  Comparar a relação ocorrência → declaração → dono e papéis, mantendo
  categoria e AS, inclusive nas ocorrências sem edição. Exigir uma medida
  independente de cobertura. O sucesso do compilador e a contagem de
  eventos têm valor diagnóstico.
- Ameaças: omitir evento após otimização, trocar dono ou alvo com contagens
  preservadas, omitir recompilação e trocar PRG, CH ou perfil entre coletas.
  Adulterar e selar novamente o fluxo para testar validação estrutural.
  O produto recebe somente a seleção e o novo nome. Fixar código antes das
  sementes finais, retirar resultados do ambiente de operação e preservar
  bytes e estado do projeto em todos os resultados.
