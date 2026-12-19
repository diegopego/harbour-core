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
  por cenário de 10,59 ms (12 módulos) e 44,71 ms (42 PRGs XHB, sem HBX).
- HTTP, quatro módulos. Carga única 197,7 ms. Medianas de consulta 0,0029 ms
  (1.000), atualização sem edição 12,5764 ms e prévia 109,7961 ms (seis cada).
  Escrita sem cronometragem. A meta de 100 ms vale para atualização.
- Etapas 0 e 1 reproduzidas. Corpus original 460/656. Das 196 ausências,
  68 exercitadas, 100 internas ou ligadas a diagnóstico e 28 em aberto.
  Ver seção 91 e python3 -B tests/ast/classify_reductions.py.
- Etapa 2, seção 92. Base ad4d439988 com check_transactions.py atualizado.
  Quatro PRGs e dois CHs. A regra com colchetes sem escape passou o array
  inteiro. Com escape, passou o elemento. Cinco edições da variável e duas
  da rotina, saída preservada e índice igual ao de sessão nova após apply/undo.
- Próxima ação: instrumentar em cópia temporária a prévia de check_session.py
  para separar cópia, perfil, análise, simulação e verificação dos vínculos.
  Manter a comparação com análise completa e medir a escrita separadamente.
