# N8.2 · Decisões e ensaio

Inspeção na revisão oficial indicada em build.py. Em harbour.y
hb_compSwitchEnd consome a lista de casos, pode resolver uma constante
ou emitir uma tabela. hbmain.c hb_compGenJumpThere corrige deslocamentos
pendentes. Um log dos pedidos iniciais perde destinos, remoções e
regravações. hbdbginf.c coleta linhas, hblbl.c rótulos, nenhum dá
todos os sucessores. O C gerado e seu CFG nem são entradas.
S2/N3–5 não dão uma identidade estável entre todos esses momentos.

Reutilizar hbdead.c e hb_compPCodeTrace, antes de testar pCodeMark
ou drenar pnJumps. O retorno ao iterador pode ser outro caminho.
Observar ambas as propostas, inclusive repetidas. A tabela oficial
escolhe o handler. hb_compPCodeSize avança inclusive sobre o bloco
embutido. hb_compCodeBlockEnd já otimiza esse corpo separadamente.
A linha é a marca do compilador como em hbdbginf, sem resolver
arquivo físico ou coluna. Não interpretar operandos de salto.

Ensaio privado inicial em -n1 -gc3 com as opções da RTL e os dois
PRGs individuais. Após correções e eventual hb_compPCodeTraceOptimizer,
antes de hb_compOptimizePCode, repetir o percurso sem NOOPfill.
Comparar com a primeira passagem efetiva logo depois. Main 204→228,
ExitKey 54→60 e Skipped 99→108 visitas. Mesmo tamanho do buffer
844, 170 e 277 bytes respectivamente. Em Skipped a marca 432
desapareceu do percurso. Mais visitas não implicam mais decisões.
Escolher exclusivamente a primeira fotografia para consultas. Não
transportar offsets para a compactação, C, ABI de chamadas ou link.
O segundo percurso só mede diferenças. Nenhum percurso reconstrói
reduções já feitas, nem prova a viabilidade das combinações.
