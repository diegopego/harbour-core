# Autoridade do recorte

Referência 4b1fbdf964b8520ccd3a03d710512e50df682f53. Caminhos e números
abaixo são dos fontes oficiais, antes do overlay. A instalação confere
os objetos do Core e a igualdade das tabelas Bison. O patch privado
observa ações existentes. Não há interpretação das instruções em N4.

## Por que a posição pode ser relacionada no caso fixo

1. Em src/compiler/harbour.y 763–793, ArgList usa os nós produzidos pelo
   parser. Em up18_call observamos os filhos sobreviventes do construtor,
   antes da redução de hb_compExprUseFunCall. Uma transformação interna
   anterior pode perder a identidade. A posição nessa lista sozinha
   não autoriza a associação.
2. Em include/hbexprb.c, hb_compExprUseFunCall distingue emissão de
   resultado e de instrução, escolhe a forma da lista e possui usCount.
   No laço real de hb_compExprUseArgList 1145–1181 o evento push acompanha
   o despacho HB_EA_PUSH_PCODE de cada filho da lista exata. O contador
   mede iterações desse laço. A consulta exige a identidade de expressão
   antes e durante a emissão, a posição e o token do argumento emitido,
   contagem do Core, quadro fixo e lista simples. Não conta opcodes.
3. Em src/compiler/hbmain.c 3050, o símbolo de chamada vem do próprio
   gerador. Na emissão da tabela e no encerramento, symbol->pFunc aponta
   para o quadro registrado. A identidade pelo ponteiro, o marcador
   local e a visibilidade STATIC sustentam o destino. Uma candidatura
   do catálogo nunca entra nessa junção. Em hbmain.c 570–585 o retorno
   de hb_compVarListAdd é o slot de pVar. No ramo PARAMETER o próprio
   compilador incrementa wParamCount e marca HB_FUNF_USES_LOCAL_PARAMS.
   Ligamos esse contador ao mesmo pVar e exigimos igualdade com o slot
   da declaração. Conferimos também o quadro efetivo em value-frame.
4. A justificativa de que essas duas posições designam a mesma entrada
   vem do Core. Em src/vm/hvm.c 2408 PUSHFUNCSYM coloca símbolo e NIL.
   Cada argumento simples por valor do exemplo ocupa uma posição, na
   ordem das emissões. Em 1772–1794 a quantidade emitida segue para
   hb_vmProc, que em 6073 chama hb_stackNewFrame. Em src/vm/estack.c
   792–823 a base aponta para o símbolo, duas posições antes do primeiro
   argumento. Para o argumento de ordem i, começando em 1, a posição é
   base + i + 1. Em hvm.c 6646–6656 o quadro de aridade igual acrescenta
   locais sem mover parâmetros. Em estack.c 876–897 e include/hbstack.h
   479 o acesso ao local de slot i usa exatamente essa posição. Essa
   igualdade justifica a junção restrita. O pacote não calcula endereços,
   comprimentos de pilha ou transferências. Não se estende a variádicos,
   omissão, NIL, excesso, referência, bloco ou lista macro.
5. Em harbour.y 421–440 a expressão de RETURN é observada antes de
   hb_compExprGenPush. Em 938 e na inicialização LOCAL é preservado o
   resultado de hb_compExprAssign, cujos dois filhos são definidos em
   src/common/expropt1.c 1175. Para a soma o cadastro antecede a
   reorganização por hb_compExprSetOperand. Lemos os filhos do nó
   resultante nas fronteiras de retorno, argumento ou atribuição.
   Os ganchos não percorrem todos os operadores. Descarte de ramo IIf
   usa a testemunha de N3. O papel discard de uma emissão é distinto.

A relação demonstrada é estrutural, condicional à chamada. É possível
ligar duas leituras à mesma declaração e mostrar que a declaração
receptora é usada em outra expressão. Isso não prova dependência entre
escrita e leitura. Faltam prova de caminho, efeitos e seleção do retorno
executado. Não calculamos valores nem observamos o programa.

## Inventário

A revisão cobre rules.json e os consumidores de 80a-80e-authority,
incluindo as retiradas S01–04, C01–02, V02 e a dívida de 80f-80j.
O01 transporta fatos, I01 expõe a consulta, V01 reutiliza vínculos e
N02 mantém apenas candidatos externos. Nenhum prazo reaberto. freeze.json
fixa os arquivos do pacote e essas dependências. freeze_n4.py verifica
também a lista histórica e mutações. history.sh executa separadamente
o congelamento antigo. O código retirado permanece histórico.

A prévia continua usando a aquisição especializada de N3. Não registra
os novos nós estruturais nessa passagem. As obrigações de identificadores,
o controle do PP e os três pares de compilação continuam ativos. Os
eventos de relação disponíveis têm selo próprio. O índice normal inclui
os nós adicionais e verifica a geração, receita, unidade, coleta, produtos,
origens, símbolos e relações serializadas. O selo detecta divergências
individuais. Quem controla o índice e recompõe todos os selos pode forjar
evidências. O pacote e o armazenamento local pressupõem confiança.
