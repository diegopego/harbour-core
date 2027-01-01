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

## Contraprovas antes da implementação

Repetir a base S3 e a cadeia N7/N6 sob montagem privada. RTL6 de
archives.sh, alert 57:21 e adir 70:4, testar colorind.o e fnsplit.o.
Quatro HBC permanecem fora. RTL7 de private.py preserva dois elos.
Confrontar membro e símbolo em laboratório com GNU ar e BFD por via
independente do leitor instalado, sem condicionar o produto a textos.
Controle normal sem marcas, comparar alocação, entradas e vetores.
Adversariais sem equivalente conhecido em hbtest conforme S4.4,
incluindo gêmeos e fraco de N6. Separar teste do elo ELF de consulta
integrada. Retirar provas, cruzar IDs, restaurar positivos e repetir
ruído e deriva. Inventário 80A–E, 17 listas conferidas. history.sh
só troca a visão histórica e não fornece autoridade.

## Nova reserva para correção do consumidor histórico

Após 55072381dd, o exemplo independente revelou falha na listagem
builds --id --details para v4. A consulta de seleção já funcionava.
Antes de corrigir, reservar listagem conjunta v3/v4 no mesmo snapshot,
leitura singular detalhada de ambos, recusa de usos cruzados e novo
sítio rt_file.prg 66:12 (atribuição direta fora das expansões HBTEST).
Novo descritor original sem teste prévio no painel, escolhido entre
os executáveis utils do censo, contrib/hbnetio/utils/hbnetio/hbnetio.hbp.
Preservar recusa de segurança se ocorrer. Repetir também os dois HBP
positivos originais sem mudança de admissão, seleção ou instrumentação.

## Reserva de cardinalidade

A inspeção de uma página histórica do guia em d8ce5897c8 trouxe também
o plano, embora o operador indicasse um único build. Em 78242395c5
queries já descartava esse ID antes de observation_rows. Exigir página
única para cada ID e vazia para ID inexistente e para deslocamento 1.
Reservar outra ocorrência em rt_misc.prg 101:14 e o HBP original do
próprio coordenador, utils/hbmk2/hbmk2.hbp, mantendo os vetos da
revisão de segurança. O ensaio de cardinalidade não autoriza alterar
quais entradas podem fornecer símbolos.
