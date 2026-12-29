# Prova no frontend

O veto de transport.decode da ABI 12 precede a verificação de lacunas.
Em hb_pp_patternReplace, logo após hb_pp_patternStuff e antes de liberar
a fonte, o observador vê a entrada até pNextExpr, a regra ativa e a lista
resultante. pp-preview é limitado a 256 bytes e 16 capturas. Ele sozinho
não demonstra proveniência. O overlay privado ABI 13 observa também a
posição no ramo numérico do PP, conservando a associação ao ponteiro
até a destruição. pp-output registra a origem do gatilho e do próprio
pResult da regra com o valor produzido. Exige uma entrada, zero marcadores,
padrão de saída e resultado unitários de tipo NUMBER decidido pelo Core.
Nenhuma interpretação do texto numérico. Outras formas continuam sem
atestado. pp-step cobre também join e a clonagem de argumentos.

Uma segunda lacuna apareceu em FunIdentCall. A redução em harbour.y
atesta a exclusão daquele IdentName como nome de chamada com seu quadro,
mesmo quando o otimizador transforma a expressão. Sem decisão correspondente
não há exclusão. O selo separa contagens de decisões da escrita de eventos.
Compilador oficial e tabelas Bison preservados. O inventário 12B continua
inalterado. Os consumidores novos são decode em modo de prévia e relation,
limitados a fatos de origem, reduções e relações de posição. Nenhum
consumidor de I01, M01, N01–03, V01–02, C01–02 ou S01–04 reativado.
