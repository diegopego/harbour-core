# Gabarito fixado antes da coleta

Intervalos em bytes [início,fim), conferidos nos arquivos do checkout.
R = leitura, W = escrita, RW = ambas. Cada alvo é a declaração física
dentro da função indicada. O gabarito manual serve apenas ao avaliador.

| Unidade | Função | Declaração, categoria e intervalo | Usos físicos esperados, linha e intervalo |
| --- | --- | --- | --- |
| slots.prg | First | x, parâmetro, 1 [16,17) | 2 [23,24) W, 2 [28,29) R, 3 [44,45) R |
| slots.prg | UP09_B | X, LOCAL, 6 [74,75) | 7 [79,80) W, 8 [97,98) R |
| double.prg | Source | x, parâmetro, 3 [66,67) | 4 [87,88) R, duas expansões |
| double.prg | Other | nenhuma | 7 [119,120) R, sem alvo local |
| joined.prg | JoinedDemo | AB, parâmetro, 3 [51,53) | 4 [74,75)+[77,78) R e [88,89)+[91,92) R |
| alert.prg | Alert | cMessage, parâmetro, 28 [765,773) | 47 [1044,1052) R condicional, 51 [1085,1093) W, 51 [1106,1114) R argumento, 80 [2062,2070) R argumento do retorno |
| alert.prg | hb_Alert | cMessage, LOCAL, 87 [2330,2338) | 111 [2658,2666) W, 113 [2717,2725) RW na linguagem e papel a verificar na evidência por referência, 116 [2845,2853) W, 118 [2952,2960) W, 123 [3112,3120) W, 153 [4084,4092) R argumento do retorno |
| alert.prg | Alert | cColorHigh, LOCAL, 30 [808,818) | 55 [1267,1277) W, 58 [1404,1414) W, 80 [2096,2106) R argumento do retorno |
| alert.prg | hb_Alert | cColorHigh, LOCAL, 88 [2348,2358) | 128 [3289,3299) W, 131 [3426,3436) W, 153 [4118,4128) R argumento do retorno |

A mutação troca somente [16,17), [23,24), [28,29) e [44,45) por
y/Y/y/y. Os intervalos ficam iguais. First(10) retorna 11 e UP09_B()
retorna 20. A troca artificial dos IDs das duas declarações mantém a
grafia canônica X e os slots esperados 1, mas deve ser rejeitada.

double.prg deve conservar dois usos expandidos no mesmo intervalo e
não ligar Other a Source. invalid.prg declara x duas vezes e deve
falhar. A consulta deve se abster mesmo se houver inserção física
depois do erro. No controle de junção os fragmentos do nome da função
são [35,41) e [43,47). Esperamos um único registro explícito diante
das duas junções adicionais em posição de expressão. tgetlist.prg
deve manter 32 declarações explícitas, a origem composta de
HBGetList_ReadModal e o auxiliar sintético do 08.

Refutam as hipóteses divergência de canal A/B/C, identidade sem elo
nativo, alvo incompatível com o gabarito, sequência PP sem entrega
do lexer, expansão colapsada ou coordenadas diferentes das acima.
Acesso por referência, atalhos do gerador, transformação sem
transferência observada, blocos e outros escopos podem produzir
abstenções individuais. As chamadas são observadas somente como
contexto de avaliação de um argumento, sem resolver seus alvos.

Controle adicional de origem parcial, registrado antes da sua execução.
Em partial.prg com -dFRAGMENT=Tail, Partial declara ATail e retorna
JOIN( A, FRAGMENT ). Esperamos um alvo nativo comprovado, leitura e
um fragmento físico A, com lacuna na contribuição de Tail da opção.

Na primeira coleta oficial, Second foi rejeitado por E0008 como
abreviação de Seconds. A função passou a se chamar UP09_B, com seis
bytes. A intervenção preservou todos os intervalos do gabarito e o
corpo das duas funções.

A primeira passagem da fixture válida encontrou a fronteira da
otimização na linha 2. Os dois tokens chegaram a expressões, mas
nenhum produziu push/pop de variável. O menor teste adicional
observa a ação oficial que descarta a leitura do lado direito
depois de fundi-la com o lado esquerdo, e apenas o caminho que
emite LOCALADDINT com o registro retornado pela busca já existente.
A previsão continua sendo dois usos, com papéis W/R e um evento
nativo de leitura–escrita compartilhado pelas duas ocorrências.
