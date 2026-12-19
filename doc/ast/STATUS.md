# Consolidação • 19/12/2026

- Base 61191faf32 em experiment/consolidate, extraída com git archive em /tmp.
  Ensaio adicional bd1a18d056 copiado sobre essa base. Sem mudanças no compilador.
- Linux, GCC 13.3.0, Make 4.3, Python 3.12.3, Bison 3.8.2, M4 1.4.19.
  HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j4.
- hbtest comum e instrumentado 5.033/5.033. Passaram check_native_syntax,
  check_hooks, check_transactions, check_session e check_index_scale.
- Observadores 3.8.2 e 3.0.2 com o mesmo controle regenerado produziram
  relatórios idênticos de sintaxe e classificação. Sem segundo build de controle.
  74 módulos em seis projetos, 231/237 avulsos aceitos, mesmas seis rejeições.
- Sem divergências de HRB ou índice nos ensaios. Medianas em 200 atualizações
  de 10,59 ms (12 módulos) e 44,71 ms (42 PRGs do XHB sem HBX).
  A meta de 100 ms vale para atualização.
- Etapas 0 e 1 reproduzidas. Corpus original 460/656. Das 196 ausências,
  68 exercitadas, 100 internas ou ligadas a diagnóstico e 28 em aberto.
  Ver seção 91 e python3 -B tests/ast/classify_reductions.py.
- Etapa 2, seção 92. Base ad4d439988 com check_transactions.py atualizado.
  Quatro PRGs e dois CHs. A regra com colchetes sem escape passou o array
  inteiro. Com escape, passou o elemento. Cinco edições da variável e duas
  da rotina, saída preservada e índice igual ao de sessão nova após apply/undo.
- Spike 32226e8c55 reproduzido por bash experiments/pp/counter/run.sh (seção 93).
  128 combinações de diretivas por cenário. Sem integração do contador.
- Seção 94, base 867e3ca90a com bench_session_preview.py. Mediana de 12
  prévias HTTP 120,914 ms, incluindo 51,166 ms de reanálise fora dos
  subprocessos e 48,212 ms de compilador. Seis aplicações com revalidação
  403,603 ms e seis desfazimentos 4,613 ms. Sem divergências nos planos.
- Próxima ação: separar em ScanCache.load os custos de leitura, JSON e
  seleção de fatos, preservando a comparação completa. Depois ampliar
  as provas de falhas transacionais.
