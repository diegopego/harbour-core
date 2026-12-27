# utils/hbmk2/examples · Lote 01

Compare composição declarativa de bibliotecas com plugins executados em fases do projeto.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### contrib.hbc

Agrega hbct e hbmzip via hbcs e acrescenta hbwin ou hbunix conforme filtro. Exemplo de dependência entre descritores.

[Fonte · 1–6](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/contrib.hbc#L1-L6) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### plug_bis.hb

hbmk_plugin_bison registra .y em init, prepara destinos C em pre_all e os entrega a hbmk_AddInput_C. Consulte BISON_BIN e HB_BISONPATH para descoberta. O plugin testa lDONTEXEC antes de hb_processRun (128). -bisonflag ainda tem TODO.

[Fonte · 1–190](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_bis.hb#L1-L190) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### plug_tpl.hb

Modelo reentrante hbmk_plugin_tpl. Inspeciona params em pre_all, grava MyVar em vars em pre_c e lê em post_all. O aviso inicial desaconselha STATIC e temporários previsíveis. Confira se pre_c ocorre no alvo investigado.

[Fonte · 1–68](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/plug_tpl.hb#L1-L68) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### xbgtk.hbc

Integra xbgtk. Windows enumera bibliotecas GTK e Linux usa substituição de comandos pkg-config em cflags e ldflags. Disponibilidade local desconhecida.

[Fonte · 1–6](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/examples/xbgtk.hbc#L1-L6) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)
