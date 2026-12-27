# . · Lote 01

Entrada do build. Para investigar uma extensão siga contrib, para a ferramenta utils e para as regras nativas config. Consulte a [política](README.md).

- [config](config/README.md) · Receitas GNU Make
- [contrib](contrib/README.md) · Construção de extensões e primeiro projeto investigado
- [src](src/README.md) · Fontes do núcleo
- [utils](utils/README.md) · Utilitários

Pendências diretas no TSV — .gitattributes, .gitignore, .travis.yml, ChangeLog.txt, LICENSE.txt, README.md, dos-make.exe, os2-make.exe, win-make.exe.

Subpastas sem mapa — .github, addons, bin, debian, doc, extras, include, lib, package, tests.

### Makefile

Orquestra DIRS via config/dir.mk. Com HB_BUILD_PARTS=compiler inclui src e utils após eventual lib/3rd. No fluxo amplo inclui doc e include. clean sem install coloca contrib antes de utils, invertendo a dependência habitual. first, clean e install tentam config/postinst.hb via hbmk2 do host quando scripts habilitados. Há aviso se faltar a ferramenta.

[Fonte · 1–55](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/Makefile#L1-L55) · [config/dir.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/dir.mk) · [config/global.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/global.mk) · [config/postinst.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/postinst.hb) · [contrib/make.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/make.hb)
