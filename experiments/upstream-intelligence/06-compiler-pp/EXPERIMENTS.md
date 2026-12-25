# Hipóteses e critérios registrados antes da coleta

A unidade é `src/rtl/tgetlist.prg`. Primeiro repetiremos a sonda de
02 com o mesmo binário de referência de 05, regras embutidas,
defines dinâmicos, `include/` e nenhum define adicional. Esperamos
erro de expressão em `include/hbclass.ch:118`, saída 1 e divergência
de PPO/PPT diante do Harbour oficial, cujo status esperado é 0.
A sonda passa callback nulo. A primeira diferença entre os dois
ambientes, por si só, não isola uma causa.

Em cada perfil, A é o binário instalado no checkout. B substitui
somente o objeto do PP para gravar os retornos nativos, inclusive NULL.
C recompila o mesmo núcleo com os coletores de 03–05. Ambos conservam
`hb_compInitPP`, o callback e a gramática do build local. O registro
marca a abertura do PRG no PP, os arquivos abertos e as consultas
efetivas do callback. Os perfis sem `-w`, com `-w2` e com `-w3`
têm a mesma unidade, diretório de trabalho e nomes de saída por
execução. Confirmaremos as opções pela ajuda e o nível efetivo em
`hbclass.ch` pelos retornos. A previsão é 0, 2 e 3. O perfil original
só pode substituir um controle se a configuração efetiva coincidir.

`hb_compMain` processa ambiente e argumentos antes de `hb_compInitPP`.
Sem `-u` ou `-u+`, as regras padrão são instaladas de tabelas e os
defines dinâmicos são adicionados sem a leitura de regras de arquivo
por `hb_pp_readRules`. Esse leitor chama `hb_pp_tokenGet`. Após
`hb_pp_reset` e `hb_pp_inFile`, as chamadas de `complex.c` entregam
tokens ao lexer do compilador, inclusive consumos auxiliares. Uma
ocorrência será enumerada no limite do PP, antes de sua classificação
pela gramática.

A previsão é que A/B/C coincidam byte a byte em stdout, stderr, PPO,
PPT e C, no mesmo processo que gera os três artefatos. Uma saída
ausente ou status diferente de zero impede a aprovação do perfil.
Em B/C também exigiremos a mesma sequência inteira de retornos,
tipos e bytes, bem como igualdade das consultas observadas. As duas
capturas usam o mesmo ponto e serializador e rodam em binários
separados. O mapa deve mostrar um único provedor de `hb_pp_tokenGet`
e o objeto oficial de `hb_compInitPP`.

Como a unidade tem outras regras e opções, um PRG mínimo isola
`#if __pragma( WARNINGLEVEL ) < 3`. Esperamos observar o ramo
`abaixo` em `-w2` e `limiar` em `-w3`. A mesma sonda de 02
nesse PRG isola o efeito da ausência do caminho de consulta.
Um PRG com include inexistente fornece um controle de falha real
para a consulta.

Todos os `HB_PP_TOKEN_KEYWORD` de B precisam aparecer no índice
de C. Uma atribuição física exige cadeia validada e bytes iguais
no intervalo da revisão consultada. Mediremos cobertura e
lacunaremos posições sem prova. Conferiremos uma consulta direta
e uma inversa por origem demonstrada no PRG e no CH. A consulta
deve recusar perfil ausente, revisão errada, omissão, processamento
falho e paridade insuficiente. Os dois QOut de 05 são o controle
barato de regressão do índice. Repetiremos o conjunto em duas
áreas vazias. Divergências serão preservadas nas observações.
