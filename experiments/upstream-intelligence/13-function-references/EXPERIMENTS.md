# Previsões e gabarito fixados antes das medições

As coordenadas são linha, coluna de byte inicial e comprimento do identificador. A expectativa de vínculo exige entrega Bison, identidade de expressão, seleção do objeto de símbolo, escrita nativa em `pFunc`, leitura final do mesmo objeto e declaração aceita pelo 07. A observação de geração num bloco precisa também do quadro de emissão do 12. Um elo ausente, ambíguo ou contraditório deve produzir abstenção. Um símbolo com ponteiro final nulo sustenta ausência de definição local comprovada. Uma unidade inválida impede todos os vínculos positivos.

## direct.prg

| Uso | Intervalo | Proprietário | Emissão | Alvo local |
| --- | --- | --- | --- | --- |
| Eval | 2,18,4 | Main 1,11,4 | expressão | sem definição local |
| Target | 2,25,6 | Main | referência | Target 10,17,6 |
| Target | 3,19,6 | Main | expressão | Target |
| Target | 3,33,6 | Main | expressão | Target |
| Wrap | 4,21,4 | Main | expressão | Wrap 19,17,4 |
| Target | 4,27,6 | Main | expressão | Target |
| Target | 5,19,6 | Main | expressão | Target |
| Target | 6,4,6 | Main | comando | Target |
| OutStd | 7,4,6 | Main | comando | sem definição local |
| hb_ntos | 7,12,7 | Main | expressão | sem definição local |
| Later | 7,54,5 | Main | expressão | Later 22,17,5 |
| Target | 12,14,6 | Target | expressão | Target |
| Target | 23,11,6 | Later | expressão | Target |

`@Target()` deve converter a expressão intermediária e emitir uma única tomada de referência antes do registro de Target. A recursão e a chamada em Later devem encontrar a associação já instalada. Não se espera uma aresta dinâmica de Eval. A troca dos IDs das duas expressões Target da linha 3 deve ser detectada pela cadeia nativa de ocorrência e expressão. Remover a associação de Target deve impedir sua confirmação, inclusive na referência antecipada. Trocar apenas os seis bytes em 5,19 por `Other_` deve levar à declaração 16,17,6, preservar os demais vínculos e mudar a saída de 21 para 48 no executável oficial.

## Outros controles

- `other.prg` tem proprietário Probe (3,10,5). Espera-se um uso de Target composto por Tar (5,17,3) e get (5,22,3), associado à STATIC 7,17,6; Missing (5,35,7) sem alvo local. A mensagem Target em 4,17,6 fica fora do recorte. O símbolo homônimo e sua função são da segunda unidade.
- `invalid.prg` contém a chamada 2,11,6 sob Broken (1,10,6). A segunda declaração de Target repete a STATIC e a unidade deve ser recusada.
- `optimized.prg` exercita Array (2,15,5), Len literal (3,11,3) e Len variável (3,26,3), sob Optimized (1,10,9). Esperam-se reconhecimento sem símbolo de chamada para os dois primeiros e chamada sem prova de definição local para o terceiro.

## dbedit.prg no perfil original do 12

| Uso | Intervalo | Proprietário lexical | Bloco | Declaração |
| --- | --- | --- | --- | --- |
| Skipped | 97,36,7 | dbEdit 60,10,6 | 97,25,1 | 367,17,7 |
| CallUser | 212,26,8 | dbEdit | — | 288,17,8 |
| CallUser | 274,26,8 | dbEdit | — | 288,17,8 |
| IsDbEmpty | 295,28,9 | CallUser 288,17,8 | — | 362,17,9 |
| IsDbEmpty | 312,37,9 | CallUser | — | 362,17,9 |

Espera-se geração como expressão nos cinco casos e associação posterior à primeira emissão. O comentário em 285,48 não constitui ocorrência. A avaliação do 12 deve manter os vínculos de nRecs e lAppend nos argumentos, a tabela do bloco externo aninhado e a abstenção de outer-param. O registro composto de HBGetList_ReadModal deve coincidir com o 08. Em dbedit, a precisão é medida somente para os cinco usos. Os demais são cobertura.

## Controles suplementares de proveniência

`partial.prg`, no perfil `-dFRAGMENT=get`, deve reter o fragmento Tar em
3,17,3 e uma lacuna para os três bytes da opção, com declaração
5,17,6 se o compilador estabelecer o vínculo. Em `optimized.prg:6:11`, a grafia
Subs deve chegar a um símbolo SUBSTR, preservando as etapas separadamente
e sem declaração local.

## Previsões refutadas na coleta inicial

A linha de Eval permanece no gabarito inicial. O objeto devolvido por
`hb_compExprNewFunCall` já era outro tipo, sem seleção de símbolo de
chamada. Isso refutou a previsão de uma emissão direta e conta como
abstenção no gabarito. O caminho oficial cria um envio de mensagem
`EVAL`. O perfil original também emitiu chamada direta para Array.
O perfil adicional `-ko` testa a previsão de `HB_P_ARRAYDIM` sem
seleção de símbolo. A nova observação no retorno da redução testa
se Len literal modifica o tipo da própria expressão.
