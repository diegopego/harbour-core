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

Recurso das duas receitas. Em OS/2 seleciona harb_os2.ico. Fora de OS/2, inclui harbour.ico somente se `__BORLANDC__` não estiver definido. Nesse ramo, a inclusão de package/harbour.rc e a referência a harbour.mft independem da guarda de Borland.

[Fonte · 1–9](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/harbour.rc#L1-L9) · [utils/hbmk2/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile) · [utils/hbmk2/hbmk2.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp)

### hbmk2.hbp

Projeto de construção do próprio hbmk2. Seleciona __hbmk_public_entry com HBMK_USE_CUSTMAIN, inclui PRG, recurso, padrões PO e HBL, oito idiomas explícitos e opções _langhb para ajuda Markdown. Compare HBMK_USE_APPMAIN no Makefile.

[Fonte · 1–38](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp#L1-L38) · [config/lang.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/lang.hb) · [utils/hbmk2/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/Makefile) · [utils/hbmk2/harbour.rc](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/harbour.rc) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### hbmk2.prg

Coordena resolução de projetos, compiladores e ligação. Para diagnosticar reconstruções e interpretar metadados consulte o [fluxo do build](_details/hbmk2.prg/fluxo.md).

[Fonte · 1–17132](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg#L1-L17132) · [contrib/make.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/make.hb) · [utils/hbmk2/examples/plug_bis.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_bis.hb) · [utils/hbmk2/examples/plug_tpl.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_tpl.hb) · [utils/hbmk2/hbmk2.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.hbp) · [hbmk2.prg · 2928–2931](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg#L2928-L2931) · [hbmk2.prg · 6037–6088](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg#L6037-L6088)

### pkg_dynl.hbm

Em hbdyn, a implib usa hb_dynsuffix ou o fallback _dll. Em Unix exceto Cygwin, L8 solicita com -ln o nome sem versão. L9 solicita extensão.major.minor fora de Darwin e Cygwin no Unix. Darwin também recebe o nome sem versão e usa major.minor antes da extensão em L10. Cygwin não recebe esses pedidos. Distinga -ln do nome de saída (-o, L22–26), do soname Linux e do install_name Darwin. A criação efetiva pode falhar em DoLink.

[Fonte · 1–29](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_dynl.hbm#L1-L29) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg) · [pkg_dynl.hbm · 8–10](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_dynl.hbm#L8-L10) · [pkg_dynl.hbm · 22–26](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_dynl.hbm#L22-L26) · [hbmk2.prg · 8217–8229](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg#L8217-L8229)

### pkg_inst.hbm

Associa classes de instfile aos instpath. Separa cabeçalhos include, testes e arquivos auxiliares. Em hbdyn escolhe lib no Unix e bin fora dele. HB_INSTALL_IMPLIB controla o destino depimplib.

[Fonte · 1–45](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/pkg_inst.hbm#L1-L45) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)
