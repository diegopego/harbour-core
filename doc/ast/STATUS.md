# Consolidação • 19/12/2026

- Branch experiment/consolidate. Plano e critérios em [roadmap.md](roadmap.md).
  Seção 99 em 4a55aa20de. Priorizar diagnóstico em compilação e intenção
  explícita. Manter -ks desligado para código novo. Preservar perfis reais.
- Linux GCC 13.3.0, Make 4.3, Python 3.12.3, Bison 3.8.2, M4 1.4.19.
  HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j4.
  Observadores 3.8.2 e 3.0.2 com o mesmo controle regenerado.
- Etapas 0 e 1. Base 61191faf32, hbtest 5.033/5.033. Passaram check_native_syntax,
  check_hooks, check_transactions, check_session e check_index_scale.
  74 módulos, 231/237 avulsos, 542/656 na união histórica de perfis.
  Restam 14 com aceitação em aberto, incluindo EXIT, STATIC e _PROCREQ_.
- Etapa 2. Seções 92 e 96 cobrem referências em CH, homônimos, classe
  gerada, perfil e recusa de captura compartilhada. Seção 97, sete reduções
  contextuais, quatro transações STEP/TO com saída 135 e undo verificado.
  Contraprova 98, regras 203–209 com -ks. A associação do operador []
  ao tipo CHARACTER mudou a execução. Dois renomes preservaram 1068b c.
  classify_reductions e check_transactions iguais nos dois observadores.
- Etapa 3. Seções 94–95. Doze prévias HTTP iguais à completa, mediana
  114,865 ms. JSON 24,418 ms. Em 200 atualizações por cenário, 11,43 ms
  (12 módulos) e 44,32 ms (42 do XHB). Meta de 100 ms só para atualização.
  Repetidos check_session, check_hooks e check_index_scale sem divergências.
- Etapa 4. check_transactions passou com ambos os observadores. Falha
  de índice após escrita requer refresh. Undo interrompido retomado com
  a mesma revisão. Sem garantia de atomicidade simultânea dos arquivos.
- Etapa 5 em curso. Verificar os critérios por fase antes de encerrar.
  O contador experimental continua isolado em experiments/pp/counter.
- Próxima ação: testar as seis produções LeftExpression em aberto em
  instruções e expressões equivalentes. Verificar quando o compilador
  rejeita a instrução ou elimina usos antes da emissão de p-code.
