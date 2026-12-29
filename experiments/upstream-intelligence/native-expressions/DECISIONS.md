# Observação no overlay privado

ABI 14, HBCI 0.12.0. A identidade começa no retorno do construtor
ao parser (register_expr), limitada às expressões com token. O cadastro
usa next_id e encerra em hb_compExprDealloc. Endereços nunca saem do
processo. O mesmo handle permite confrontar os estados na entrada e na
saída de HB_EA_REDUCE em hb_compExprUseFunCall. ExprType e descrição
vêm do Core, constantes de GCC. Não rastreamos bijeções internas do
memcpy nem todas as expressões temporárias. O construtor pode ele próprio
reescrever antes do cadastro. Descarta-se a conclusão sem observação.
A baixa por si só não prova eliminação. Os dois caminhos de liberação
de hb_compExprReduceIIF informam qual braço foi excluído.

A primeira coleta direta de Alert mostrou três transições de 20 para 5
e uma relação recíproca entre receptor e mensagem antes de bind A.
A marca A fica no próprio ponto da atribuição oficial de VARREF.
O nome da mensagem é decisão de emissão, o método executado permanece
desconhecido. Nenhum seletor ou intrínseco é reconhecido no observador.
Revisados rules.json e consumers de freeze.json 12B. Nenhum uso novo das
réplicas expiradas. Os consumidores usam apenas identidade, posição,
tipo de nó, transições e vínculos do frontend. Mantidos controles 12C.

O primeiro ensaio instalado recusou Alert por tipo sem atestado. Além
dos 16 alvos há STATIC de módulo, com usos em mais de uma rotina.
A decisão AsType já acompanhava a inserção. O observador agora a publica
também para esse quadro. O dono é identificado pela unidade e nome de
módulo, sem inventar posição. Só aceitamos STATIC de módulo sem inicialização
observada e não o oferecemos como alvo.

A projeção da prévia compara todos os passos por intervalo, inclusive
pares receptor/seletor, seleção de símbolo e bytes de resultado de String
até 64 bytes. Apenas esse resultado com testemunho de chamada e a mensagem
com verificação recíproca e emissão A podem encerrar as respectivas
lacunas. Permanecem obrigatórias as demais provas, incluindo todo
IdentName. O índice conserva a lacuna de resolução convencional.
O descarte ainda veta a prévia. Uma declaração sem uso observado não
supre uma obrigação. Nenhum consumidor legado desativado foi reativado.
