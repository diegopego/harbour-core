# Previsões e gabarito antes da coleta

As colunas abaixo são físicas, começam em 1 e contam bytes. O
avaliador converte cada sítio para um intervalo pelo tamanho escrito
no gabarito. R é leitura, W é escrita, RW é ambas e ? é abstenção.

| Unidade | Declaração esperada | Usos esperados (linha:coluna, papel) |
| --- | --- | --- |
| alert.prg | 25:8 s_lNoAlert, módulo | 37:7 R, 38:7 W, 41:7 R em Alert. 95:7 R, 96:7 W, 99:7 R em hb_Alert. 159:4 W em __NoNoAlert |
| statics.prg | 1:8 shared, módulo | 5:4 W, 5:14 R, 7:13 R em UP11_A. 11:4 W, 11:14 R, 13:13 R em UP11_B. 16:4 W em UP11_Reset |
| statics.prg | 4:11 count, UP11_A | 6:4 W, 6:13 R, 7:21 R |
| statics.prg | 10:11 count, UP11_B | 12:4 W, 12:13 R, 13:21 R |
| statics.prg | 19:23 shared, parâmetro de UP11_Shadow | 20:11 R |
| alert.prg | 87:10 cMessage, hb_Alert | 113:10 RW se o alvo tiver referência consumida por PLUSEQPOP |
| alert.prg | 90:10 cString, hb_Alert | 113:27 ?, referência do receptor. 113:79 R, argumento |
| oper.prg | 1:21 x, UP11_Oper | 2:4 W, 3:4 W, 3:9 R, 4:4 RW com prova de consumo, 5:20 ?, 6:11 R |
| oper.prg | 1:24 y, UP11_Oper | 2:9 R, 4:25 ?, passagem por referência dentro do operando direito |

Em alert.prg com `-undef:HB_CLP_UNDOC` espera-se que as oito posições
de s_lNoAlert e a PROCEDURE desapareçam do fluxo ativo e que a linha
113 preserve os papéis. A base 09 deve ter sete usos de s_lNoAlert
sem vínculo e dois acessos indeterminados na linha 113.

Em statics.prg, a inicialização deve ser separada das escritas explícitas.
A ocultação por parâmetro é uma previsão sujeita à decisão oficial.
O controle de troca dos dois IDs de count deve errar seis vínculos.
A mutação troca count/Count/COUNT em 4:11, 6:4, 6:13 e 7:21
por total/Total/TOTAL. As demais identidades devem preservar proprietário,
origem, posição e relações, comparadas por estrutura. Espera-se que
a execução das duas variantes produza `11,2;13,110;14,3;12,120;77`.

Divergência pública de bytes ou status, divergência PP/lexer/registro,
identidade sem inserção e retorno nativos, posição divergente ou perda de
controles anteriores refutam a prova correspondente. Ausência do recibo
da referência do operando esquerdo ou do evento de emissão impede
classificar o alvo como RW por consumo. Referências vizinhas conservam
sua própria classificação. O gabarito fica fora dos hooks de coleta.

## Primeira coleta

O compilador aceitou o parâmetro homônimo da variável de módulo.
Nas quatro atribuições numéricas da fixture de STATIC, ele fundiu a
expressão da direita com a da esquerda. A primeira coleta preservou a
seleção na expressão sobrevivente e deixou quatro leituras físicas sem
vínculo. A revisão do coletor passou a percorrer a relação de fusão
nativa já observada no 09. O acesso de cada lado usa o evento de
consumo quando disponível. A prova de vínculo por seleção e fusão
é independente desse evento.

O gabarito de acesso também foi conferido retirando os eventos de
consumo após a coleta. Esse controle preserva as relações de
declaração e deixa as referências sem classificação de efeito.
