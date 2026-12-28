# contrib · Lote 01

Construção de extensões e primeiro projeto investigado. contrib/Makefile linha 8 usa hbmk2 do host para chamar make.hb.

## Do JSON ao grafo
Compare [produtor](../utils/hbmk2/_details/hbmk2.prg/fluxo.md) com call_hbmk2_hbinfo (492–537). Em sucesso lê targettype, outputname, dynsuffix, platform e hbctree. Falha de decodificação gera aviso e o acesso protegido admite string vazia. Caminhos são separados por LF, rebaseados e convertidos a .hbp. DOS ignora nomes longos. A diferença de comprimento após LTrim mede a indentação porque src/rtl/trim.c (53–57, 87–97) usa HB_ISSPACE, que inclui HB_CHAR_HT em include/hbdefs.h (1728–1731).

DeptLinesToDeptPairList limita saltos de profundidade (654–666) e liga pai a filho. TopoSort invalida arestas processadas e avisa sobre resíduos circulares (681–720). Inferência: a lista retornada pode ser parcial. Não use sucesso da consulta como prova de dependências satisfeitas.

- [hbmemio](hbmemio/README.md) · Arquivos em memória acessíveis por operações de arquivo

Pendências diretas no TSV — Makefile, hbplist.txt, hbpost.hbm, hbpre.hbm.

Subpastas sem mapa — 3rd, gtalleg, gtqtc, gtwvg, gtwvw, hbamf, hbblat, hbblink, hbbmp, hbbz2, hbbz2io, hbcairo, hbcomio, hbcomm, hbct, hbcups, hbcurl, hbdoc, hbexpat, hbfbird, hbfimage, hbformat, hbfoxpro, hbfship, hbgd, hbgs, hbgt, hbgzio, hbhpdf, hbhttpd, hblzf, hbmagic, hbmisc, hbmlzo, hbmxml, hbmysql, hbmzip, hbnetio, hbnf, hbodbc, hboslib, hbpgsql, hbpipeio, hbrun, hbsms, hbsqlit3, hbssl, hbtcpio, hbtest, hbtinymt, hbtip, hbtpathy, hbunix, hbwin, hbxdiff, hbxpp, hbzebra, hbziparc, rddads, rddbm, rddmisc, rddsql, sddfb, sddmy, sddoci, sddodbc, sddpg, sddsqlt3, xhb.

### make.hb

Orquestrador chamado por contrib/Makefile (8). Converte descritores em pares, usa TopoSort (394, 681) e percorre DESCEND (444). Ajusta _HB_DYNSUFF e -hbdyn no ramo dinâmico. Limpa opções ambientais, desliga HBM automático e envolve o projeto com hbpre e hbpost (539–577). Veja o contrato abaixo.

[Fonte · 1–778](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/make.hb#L1-L778) · [contrib/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/Makefile) · [include/hbdefs.h](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbdefs.h) · [src/rtl/trim.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/rtl/trim.c) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)
