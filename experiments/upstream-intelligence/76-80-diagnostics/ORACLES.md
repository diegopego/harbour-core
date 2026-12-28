# Controles prévios

| Etapa | Pergunta e oráculo independente | Controle negativo e fronteira |
|---|---|---|
|76|A recusa distingue a causa? dynamic.prg contém &cInput. local.prg declara nTotal apenas sem C53. Result tem parent na sessão ST do 10|Alert 28/37 para cNormal cabe em 11, não em 2. Duas posições na linha não resolvem o evento|
|77|Em gc0, duas chamadas iguais de Str no mesmo dono admitem associação única? Não. Em donos distintos, mover linhas e reordenar funções preserva o contexto|Duplicação no dono exige revisão mesmo com contagem igual. Não atribuir endereço de execução|
|78|Trocar dono B por C preservando A e a quantidade mantém a dívida? C é nova. Alterar CH transitivo ou perfil quebra o contexto|Deslocamento de linhas preserva A. Exceção expirada não cobre A|
|79|Com chamada direta de Str selecionada, qual nível impede a entrega? Apenas bloqueio. Macro não é prova de chamada|Erro de compilação, estado obsoleto e configuração inválida não são violações. Comparar warning e produto do mesmo build|
|80|hbi18n.hbp inclui hbi18n.prg com chamadas de Len e directry.ch. É possível revisar essas chamadas sem editar consumidor?|Build hbmk2 misto sem política deve continuar igual ao retorno ao legado. Não concluir seleção de provedor|
