# utils/hbmk2 · Lote 01

Construção e implementação do orquestrador. Os exemplos mostram como estendê-lo e doc e po acompanham sua interface.

- [doc](doc/README.md) · Produtos de ajuda para consulta
- [examples](examples/README.md) · Compare composição declarativa de bibliotecas com plugins executados em fases do projeto
- [po](po/README.md) · Mensagens para localização

Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### Makefile

Makefile seleciona HB_LIBS_ST_RDD se HB_MT=no, senão MT. Compila hbmk2.prg com HBMK_USE_APPMAIN e cabeçalhos embutidos, inclui harbour.rc e delega a config/bin.mk. Compare a entrada do HBP.

[Fonte · 1–35](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile#L1-L35) · [config/bin.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/bin.mk) · [utils/hbmk2/harbour.rc](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/harbour.rc) · [utils/hbmk2/hbmk2.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### harbour.rc

Recurso das duas receitas. OS/2 seleciona harb_os2.ico. No outro ramo o ícone é condicionado a Borland, mas a inclusão de package/harbour.rc e do manifesto fica fora dessa guarda.

[Fonte · 1–9](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/harbour.rc#L1-L9) · [utils/hbmk2/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile) · [utils/hbmk2/hbmk2.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp)

### hbmk2.hbp

Projeto de construção do próprio hbmk2. Seleciona __hbmk_public_entry com HBMK_USE_CUSTMAIN, inclui PRG, recurso, padrões PO e HBL, oito idiomas explícitos e opções _langhb para ajuda Markdown. Compare HBMK_USE_APPMAIN no Makefile.

[Fonte · 1–38](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp#L1-L38) · [config/lang.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/lang.hb) · [utils/hbmk2/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile) · [utils/hbmk2/harbour.rc](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/harbour.rc) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### hbmk2.prg

Coordena resolução de projetos, compiladores e ligação. Para diagnosticar reconstruções e interpretar metadados consulte o [fluxo do build](_details/hbmk2.prg/fluxo.md).

[Fonte · 1–17132](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg#L1-L17132) · [contrib/make.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/make.hb) · [utils/hbmk2/examples/plug_bis.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_bis.hb) · [utils/hbmk2/examples/plug_tpl.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_tpl.hb) · [utils/hbmk2/hbmk2.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp)

### pkg_dynl.hbm

Política HBM para hbdyn. Define implib com fallback _dll, links versionados Unix, soname Linux e install_name Darwin. Confira a posição da extensão no nome Darwin antes de procurar o produto em bin.

[Fonte · 1–29](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_dynl.hbm#L1-L29) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### pkg_inst.hbm

Associa classes de instfile aos instpath. Separa cabeçalhos include, testes e arquivos auxiliares. Em hbdyn escolhe lib no Unix e bin fora dele. HB_INSTALL_IMPLIB controla o destino depimplib.

[Fonte · 1–45](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_inst.hbm#L1-L45) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)
