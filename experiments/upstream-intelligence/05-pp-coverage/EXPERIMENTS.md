# Previsões registradas antes da prova

1. Em survivor, os bytes [66,70) são `QOut`. A inversa de 04 lista
   survivor como coberto com zero vínculos. A sonda oficial deve mostrar
   o primeiro `QOut` no retorno. O contraexemplo cai se algum desses
   três fatos não se confirmar.
2. O tipo público nativo `HB_PP_TOKEN_KEYWORD` deve bastar para enumerar
   todos os retornos dessa classe sem lista de grafias. Qualquer falta,
   extra, duplicata, alteração de ordem ou diferença nos canais públicos
   refuta a paridade. Um identificador escolhido depois de congelar o
   coletor deve aparecer no índice.
3. O gabarito de 03 e as posições publicadas em 04 devem confirmar as
   mesmas 31 origens e três abstenções, sem erros nos 34 alvos de
   regressão. As 41 mutações anteriores e as três de twice devem repetir
   o efeito publicado. Elas são uma aferição à parte.
4. No controle novo, escrevemos no CH uma tradução que produz um
   literal dentro da captura de uma segunda tradução. O gabarito prevê
   literal → cópia para a primeira ocorrência de Tick e uma raiz
   independente no PRG para a segunda. Editar o literal para LeftHit
   deve dar LT, e editar o PRG deve dar TL, a partir de TT.
5. Os dois QOut de survivor devem ter origens distintas. Editar cada
   intervalo para uma função de controle deve mudar somente a posição
   correspondente no fluxo do compilador. Os dois Tick conservam as
   posições de 04. Os perfis opostos devem dar zero observado para os
   intervalos explícitos do CH inativo. Os usos repetidos do mesmo
   argumento e as duas invocações de twice preservam multiplicidade.
6. Um vínculo requer uma cadeia nativa e validação dos bytes. Zero
   observado exige domínio explícito e enumeração íntegra. Perda de
   origem pode deixar lacunas nesse conjunto. Revisão, caminho,
   configuração ou intervalo ausentes, entrada em memória e erro
   devem poder produzir insuficiência. Remover uma linha da cópia dos
   dados deve falhar antes da consulta.
7. O PRG real escolhido é `src/rtl/valtype.prg` se versionado na base.
   Se não existir, usamos `src/rtl/tgetlist.prg` se versionado.
   A amostra será uma única unidade da RTL com regras padrão e includes
   de `include/`, sem execução e sem seleção pelo resultado.

## Prova inicial, antes da coleta geral

Os bytes, a inversa publicada e a sonda oficial confirmaram a previsão.
A inversa devolveu `covered` com zero para `[66,70)`. A sonda nativa
entregou `QOut` nas sequências 17 e 30. Os hashes públicos coincidiram
com os de 04. [Registro inicial](results/initial.json)

Com `collect.py` congelado no SHA-256
`91da940adc8d551dcb3d9b73ce06c8cfa180d21d4923c9e63361da223cbfb18b`,
foi escrita a fixture de identificador novo. O verificador confere o
hash congelado e os dois registros do identificador. A avaliação
posterior usa o gabarito publicado só na regressão. A matriz de entrada
tem sua própria lista de unidades, perfis e alterações de fixture e
fica disponível para a coleta antes da avaliação.
