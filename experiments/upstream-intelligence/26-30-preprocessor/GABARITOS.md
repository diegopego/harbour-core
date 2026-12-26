# Gabaritos · Ciclo 2

| Etapa | Fonte | Resultado esperado |
|---|---|---|
| 26 | main.prg inclui top.ch duas vezes, que inclui choice.ch | Duas cadeias distintas, na ordem oficial. Perfil A busca a/ antes de b/. Perfil B faz o inverso. A criação e remoção de a/choice.ch invalidam A depois de um miss. |
| 27 | #define PICK Alpha, #define PICK Beta, #undef PICK | Os usos antes e depois da redefinição apontam a identidades distintas. Depois da remoção, PICK permanece no PPO. |
| 28 | ? ft_GCD( 6, 9 ) e controle LOCAL | A chamada conserva o token capturado. O QOut introduzido pela regra só tem origem composta. |
| 28 | Regra CH que repete captura e forma nome por concatenação | Manter expansões e chamadas distintas. Um nome formado de partes não ganha intervalo físico único. |
| 29 | Três unidades incluem a regra, uma com ramo inativo | Três inclusões possíveis para impacto. Duas expansões e duas chamadas observadas. Após editar o CH, manter histórico original. |
| 30 | Reservas contrib/hbmlzo, utils/hbtest/rt_class.prg e tests/clsicast.prg, conforme disponibilidade | Compilar com receita revista. Registrar a primeira resposta mesmo em caso de recusa. |
| B | contrib/hbtip/encqp.prg | Receita sem gc3, pragma altera o modo e emissão oficial comprova gc3. |
