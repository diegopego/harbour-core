# Gabarito manual anterior à coleta

Primeiro serão compiladas duas unidades com uma FUNCTION pública.
As posições abaixo começam em 1 e foram escolhidas pela leitura
das fixtures. A concatenação precisa aparecer no ramo nativo.
O registro deve receber a mesma sequência que o IdentName de Bison.

| Unidade ou perfil | Valor PP → símbolo esperado | Fragmentos físicos em ordem |
| --- | --- | --- |
| ab-c | AbC → ABC | PRG 2:16 Ab, 2:20 C |
| a-bc | AbC → ABC | PRG 2:16 A, 2:19 bC |
| ab-c esquerda | XbC → XBC | PRG 2:16 Xb, 2:20 C |
| ab-c direita | AbD → ABD | PRG 2:16 Ab, 2:20 D |
| three | A_b_C_d → A_B_C_D | PRG 2:15 A_b, join.ch 2:35 _, PRG 2:20 C_d |
| three esquerda | Z_b_C_d → Z_B_C_D | mesmos intervalos, Z_b à esquerda |
| three direita | A_b_E_d → A_B_E_D | mesmos intervalos, E_d à direita |
| three literal | A_bXC_d → A_BXC_D | mesmos intervalos, X no CH |
| repeat | AbAb → ABAB | PRG 2:14 Ab duas vezes |
| option, -dFRAGMENT=Tail | ATail → ATAIL | PRG 2:16 A, Tail sem arquivo |
| direct | AbC → ABC | PRG 1:10 AbC, uma raiz e nenhuma junção |

Os mutantes substituem somente os bytes do intervalo previsto.
As mudanças devem aparecer no C de A e no símbolo registrado. Se a
sintaxe precisar de ajuste, o gabarito será atualizado em seção datada
pela etapa antes de avaliar a nova fixture. Igualdade de grafia
sozinha deve reprovar quando os limites ou as raízes forem trocados.
A repetição exige duas posições no resultado e a mesma raiz física.
A hipótese para a fixture repeat inclui uma cópia nativa após a junção.

No nested do 02, a previsão para o retorno PP de LeftHit é Left do
primeiro argumento de OUTER e Hit do segundo, no PRG 5:17 e 5:23.
O LeftHit da declaração em functions.ch é um controle independente.
O interesse em nested termina no retorno do PP observado.

A hipótese para o caso real é que a implementação de ReadModal obtenha
do PRG duas contribuições e da tradução em hbclass.ch uma terceira.
O símbolo na classe pode vir de outra transformação. Serão confrontados
o perfil original e -undef:HB_COMPAT_C53. O perfil ativo será decidido
pelas saídas oficiais. Para outras lacunas será verificada cada
identidade de retorno, inclusive cadeias que possam terminar antes
da junção ou carecer de coordenadas.

Paridade A/B/C exige status e bytes integrais dos cinco canais e
igualdade B/C nos retornos e decisões do compilador. Uma associação
só é aceita após validar vida, ordem, valores e concatenação dos
operandos, a entrega final e os bytes das raízes. Ausência de aresta,
coordenada, ou paridade impede afirmar aquela origem integral.
A matriz do 07 é controle obrigatório de regressão.

## Após a primeira matriz

DECL expandiu antes da junção em repeat. O caso permanece como prova de
multiplicidade. O controle copiado usa BUILD, que emite DECL envolvendo
dois argumentos já adjacentes. Para `BUILD( Ab, C )`, espera-se
`AbC → ABC`, raízes em copy.prg 2:8 e 2:12 e ao menos uma cópia nativa
da identidade composta após a junção.

A primeira coleta real apontou para as grafias de ReadModal nas linhas
78 e 80 da classe. A conferência acrescentada verifica os intervalos
manualmente nessas linhas, as expansões nas linhas 146 e 148 de
implementação e a ausência das ocorrências CLASS HBGetList dessas linhas
na árvore de ancestralidade do nome entregue.
