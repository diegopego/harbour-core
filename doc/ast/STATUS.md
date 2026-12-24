# Consolidação • 23/12/2026

- Branch experiment/consolidate. Plano e trilha em [roadmap.md](roadmap.md).
  Base 22f93e32ae com mudanças da seção 101. Perfil Harbour, -ks desligado
  para código novo. Preservar opções reais dos projetos existentes.
- Linux GCC 13.3.0, Make 4.3, Python 3.12.3, Bison 3.8.2, M4 1.4.19.
  Controle regenerado anterior, observadores 3.8.2 e 3.0.2.
  Recompilado compilador convencional isolado para prova de aviso e HRB.
- Etapas 0 e 1. Base 61191faf32, 74 módulos, 231/237 avulsos,
  548/656 na união histórica de perfis. Oito casos de aceitação abertos.
- Etapa 2. Seções 92 e 96–98 cobrem CH, classes, perfil, nomes contextuais
  e indexação. Seção 101 recupera variáveis descartadas por array e IIF
  constante com busca nativa sem efeitos, fluxo v7 e discardedBinding.
  Quatro e duas edições por escopo, saída 16 6 e undo. CH compartilhado
  recusado. Aviso W0003 e HRB preservados, sem slot de captura descartada.
  Limites: rotinas, aliases, macros, blocos inteiros e outros descartes.
- Etapas 3 e 4. Repetidos check_hooks (hbtest 5.033), check_session,
  check_index_scale, check_transactions e classify_reductions. As duas
  últimas suítes com ambos os observadores, sem divergência de relatório.
  Em 200 atualizações por cenário, 14,36 ms (12 módulos) e 57,43 ms (XHB).
  HTTP, seis atualizações 15,6824 ms, seis prévias 134,7776 ms de mediana.
  Medições com compilações locais em paralelo em parte da rodada.
  Undo e recuperação verificados. Atomicidade é por arquivo.
- Etapa 5 em curso. Contador isolado em experiments/pp/counter.
- Próxima ação (seção 101): recuperar rotina Worker em IIF(.T.,1,Worker())
  quando a declaração está noutro PRG ou é estática. A prévia ainda edita
  só a declaração. Testar resolução final sem criar slot, origens CH e
  análise incremental. Depois tratar as oito pendências de aceitação.
