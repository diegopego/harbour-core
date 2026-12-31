# Fronteiras de evidência

* 01-tools mostrou a sensibilidade de clangd à unidade agregadora ST/MT.
  Serena usa o mesmo servidor. 15-harbour-c e observe-link separam
  relocação, membro e seleção. O linker decide a oferta C, sem revelar
  quais itens entram em uma tabela Harbour. Reuso de ld, nm e mapa no
  laboratório. Clang sobre hvmall.c confirma as três referências de
  __clsAddMsg a hb_clsAddMsg nessa configuração. Sem inferir flags do
  objeto distribuído. Recompilação privada -g -O0 -Iinclude, ST, e
  hbmk2 -gtstd -trace. Risco de flags e headers divergentes.
* GDB após a escrita em classes.c:3080 e no símbolo do corpo diferencia
  criação e entrada. Exige ptrace e DWARF, depende do ponto no fonte,
  otimização e produto. Controle de laboratório só para esta sessão.
  Não é protocolo de sessão, prova de completude nem entrada do índice.
  A instrumentação 80I também exigiria execução. Não executar o Core.
* Em S2 a referência já sobrevive a hb_compCheckPassByRef via up18_funref,
  invoke F e pFunc. Perde-se a relação com o envio, e location não tem
  intervalo simples para a expansão composta. O observador de chamadas
  cobre asFunCall. ObjectMethod usa asMessage, ver expropt1.c:737.
  Observar a lista quando a produção oficial a instala no nó, antes da
  redução. Preservar entradas do padrão PP por identidade da expansão,
  incluindo grafias que viram strings. Expor declaração independente
  de DecMethod se o compilador a produzir. Nunca interpretar posições
  como assinatura, casar nomes, reconstruir pilha ou classificar
  automaticamente o receptor. Aplicar a qualquer envio no recorte.
