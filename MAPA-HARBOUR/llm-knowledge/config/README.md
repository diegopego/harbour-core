# config · Lote 01

Receitas GNU Make. bin.mk combina regras de linguagem e escolhas por plataforma e compilador.

- [aix](aix/README.md) · Ligação em etapas e bibliotecas de sistema do AIX
- [android](android/README.md) · Adapta regras Linux e redireciona a variante ARM
- [beos](beos/README.md) · Ferramentas GNU com caminhos e bibliotecas específicos de BeOS
- [bsd](bsd/README.md) · Alternativas de compilador BSD com bibliotecas de sistema comuns
- [common](common/README.md) · Receitas compartilháveis de ferramentas

Pendências diretas no TSV — detect.mk, detfun.mk, detplat.mk, dir.mk, dirsh.mk, doc.mk, doscp.exe, dosecho.exe, dosmkdir.exe, dosrm.exe, dyn.mk, global.mk, globsh.mk, header.mk, install.mk, instsh.mk, lang.hb, lang2po.hb, lib.mk, libbin.mk, none.mk, os2cp.exe, os2mkdir.exe, os2rm.exe, po2lang.hb, postinst.hb, prg.mk, res.mk, rules.mk.

Subpastas sem mapa — cygwin, darwin, dos, hpux, linux, minix, os2, qnx, sunos, symbian, vxworks, wasm, wce, win.

### bin.mk

Monta executáveis. BUILD_SHARED depende de LIBS recursiva e HB_BUILD_SHARED=yes (8–15). No ramo compartilhado as variantes RDD ST e MT convergem em HB_DYNLIB_BASE. Compare a composição estática até 119. Define HB_LINKING_RTL e VMMT, incorpora libs.mk e compilador da plataforma, c.mk, prg.mk e res.mk e prepara BIN_FILE para instalação. Veja o consumidor utils/hbmk2/Makefile.

[Fonte · 1–191](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk#L1-L191) · [config/c.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/c.mk) · [config/global.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/global.mk) · [config/prg.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/prg.mk) · [config/res.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/res.mk) · [utils/hbmk2/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile)

### c.mk

Forma ALL_C_OBJS com C, C++, Objective-C, assembly, principal e parser. YACC_DEPEND ordena dependentes. HB_REBUILD_PARSER=yes invoca YACC, o ramo alternativo copia .yyc e .yyh para C e cabeçalho.

[Fonte · 1–30](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/c.mk#L1-L30) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk)
