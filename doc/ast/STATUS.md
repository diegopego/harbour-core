# Consolidação • 19/12/2026

- Branch experiment/consolidate. Plano e critérios em [roadmap.md](roadmap.md).
  Base 26a54c9bdb com mudanças de consumo do fluxo em 86c65c3d70 e
  check_transactions.py da seção 96. Nenhuma mudança no core neste lote.
- Linux GCC 13.3.0, Make 4.3, Python 3.12.3, Bison 3.8.2, M4 1.4.19.
  HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j4.
  Observadores 3.8.2 e 3.0.2 com o mesmo controle regenerado.
- Etapas 0 e 1. Base 61191faf32, hbtest 5.033/5.033. Passaram check_native_syntax,
  check_hooks, check_transactions, check_session e check_index_scale.
  74 módulos, 231/237 avulsos, 460/656 reduções e 68 adicionais na seção 91.
  Restam 28 com aceitação em aberto, incluindo 10 nomes contextuais.
- Etapa 2. Seções 92 e 96 cobrem referências em CH, homônimos, classe
  gerada, perfil e recusa de captura compartilhada. Faltam contraprovas
  para nomes contextuais e chamadas indiretas em macros.
- Etapa 3. Seções 94–95. Doze prévias HTTP iguais à completa, mediana
  114,865 ms. JSON 24,418 ms. Em 200 atualizações por cenário, 11,43 ms
  (12 módulos) e 44,32 ms (42 do XHB). Meta de 100 ms só para atualização.
  Repetidos check_session, check_hooks e check_index_scale sem divergências.
- Etapa 4. check_transactions passou com ambos os observadores. Falha
  de índice após escrita requer refresh. Undo interrompido retomado com
  a mesma revisão. Sem garantia de atomicidade simultânea dos arquivos.
- Etapa 5 em curso. Verificar os critérios por fase antes de encerrar.
  O contador experimental continua isolado em experiments/pp/counter.
- Próxima ação: testar STEP e TO como nomes em contextos distintos
  com e sem std.ch. Comparar PPT, token do léxico, redução, vínculo e
  trecho editável antes de ampliar os testes de renomeação.
