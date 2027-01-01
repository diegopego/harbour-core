# Seleção anterior ao produto

S3 limpo, referência externa verificada, build
5fa7787608060a6681210ceab30bc89875c018e5a51a54e3819e754d5f5ef224.
13/13 PRG, 38 slots com seleção direta. Em hbtest.prg 85 slots,
68 com final, 17 selecionados. Controle 147:4 Main_HVM em rt_hvm.prg
52:11. Primeiros três símbolos externos distintos da tabela sem seleção
com sítio consultável no início de Main. 111:4 OUTSTD, 112:59 HB_EOL,
126:14 LOWER, todos com final e static-link-proof. Medir todos os
slots, inclusive sem final, sem extrapolar a ocorrências.

Dos 105 descritores de census.tsv priorizar executáveis simples em
utils e tests, sem pacotes, geração ou dependências de plataforma.
Reservar tests/hbpp/hbpptest.hbp, uma entrada e -nulrdd, primeira
chamada __pp_init e demais slots, para depois do SHA. Reserva adicional
rt_date.prg. hbi18n tem condição de plataforma e -shared fora do filtro,
extend1 usa -warn, hbformat/utils requer HBC. Manter o veto e repetir
os controles S3. Demais fora da amostra, sem inferir composição do censo.
