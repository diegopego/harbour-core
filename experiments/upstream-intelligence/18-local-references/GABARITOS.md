# Gabaritos manuais

Coordenadas em bytes, base 1, conferidas no fonte antes de coletar o 18.
Salvo indicação, receita direta gc0, regras padrão, sem defines adicionais.
Para os PRGs do Core, usar `-I include`. A inversa é a projeção das
ocorrências abaixo, sem qualquer inferência de exaustividade.

| Caso | Proprietário e categoria | Declaração | Ocorrências exigidas | Justificativa |
| --- | --- | --- | --- | --- |
| identity | FORMAL, PARAMETER X | 1:18 | 3:13 R | argumento formal lido no lado direito |
| identity | FORMAL, LOCAL OTHER | 2:10 | 3:4 W, 4:11 R | lado esquerdo e RETURN |
| identity | LOCALOWNER, PARAMETER SEED | 6:22 | 7:15 R | valor no inicializador de X |
| identity | LOCALOWNER, LOCAL X | 7:10 | 8:13 R, 9:4 W, 9:17 R, 10:11 R | caixa, argumento e lados distintos |
| identity | LOCALOWNER, LOCAL SPARE | 7:21 | 8:4 W, 10:15 R | segunda declaração da lista |
| identity | LOCALOWNER, LOCAL UNUSED | 7:28 | nenhuma observada | lista vazia com cobertura parcial |
| dirscan | HB_DIRREMOVEALL, LOCAL CPATH | 83:17 | 86:7 W, 87:24 R, 88:24 R, 90:7 W, 90:30 R, 91:41 R, 94:38 R, 99:22 R | atribuições e argumentos em contexto nomeado |
| dirscan | HB_DIRSCAN, PARAMETER CPATH | 75:22 | 76:53 R | leitura no argumento, excluir homônimos |
| wait (reservado) | __WAIT, LOCAL CKEY | 52:10 | 65:10 W, 66:18 R, 67:20 R, 69:13 W, 77:11 R | atribuições, argumentos e retorno |
| wait (reservado) | __WAIT, PARAMETER XPROMPT | 49:18 | 56:15 R, 56:63 R | condição e argumento |
| switch, original | SWITCHLINK, PARAMETER X | 1:22 | 3:11 R | argumento formal |
| switch, alterado | SWITCHLINK, LOCAL X | 2:10 | 3:11 R, mesmo intervalo | trocar `( x )` por `(   )` e `// LOCAL x` por `LOCAL x   `, preservando comprimentos |
| identity, alterado | LOCALOWNER, LOCAL X | 9:10 | 10:13 R, 11:4 W, 11:17 R, 12:13 R, 13:11 R | prefixar comentário e linha vazia, inserir `spare := x` |

Inicialização de X em identity e limits, na mesma posição de declaração
sem criar outra ocorrência na inversa. O inicializador lê SEED em 7:15 ou
4:15, respectivamente. Na revisão editada de identity a posição de
declaração muda para 9:10.

| Fronteira em limits | Prova ou abstenção esperada |
| --- | --- |
| 5:4, x++ | Sem vínculo se o opcode local passa fora dos ganchos. Nunca contar simples leitura como operação inteira. |
| 6:4, x += seed | Vínculo para 4:10 se a resolução com expressão chega ao gerador por referência. Acesso indeterminado permitido. |
| 7:23, @x | A, endereço de 4:10, sem inferir escrita pelo chamado. |
| 8:13, captura | Abstenção por escopo de bloco ou ausência de prova naquele ponto. |
| 9:13 e 9:17, homônimo do bloco | Abstenção. Nenhum dos pontos pode aparecer como uso de 4:10. |
| 10:4, expansão TOUCH | Sem vínculo físico. Eventos com origem perdida só justificam lacuna da unidade. |
| 11:11, RETURN x | R de 4:10, controle após os casos de fronteira. |

No gc3 repetir identity e limits. Os controles operacionais e os oráculos
de parâmetros do 17 são executados sobre a mesma extensão. O parâmetro
de bloco homônimo é um teste de compilação antes de qualquer afirmação
sobre sua aceitação.
