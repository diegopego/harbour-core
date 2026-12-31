# S3.1 antes da implementação

Base 3ce0d3c752bbb3dfa94039ce45380ab3e90794b1. Inventário instalado
inventory.scan, checkout Git, sem mapa ou experimentos. census.tsv tem
caminho, PRGs vizinhos, linhas contendo .prg e linhas que correspondem
literalmente a arquivos presentes. São localizadores. Dos 105 HBP, 29
têm duas ou mais linhas, incluindo dbu e rl sem os fontes, superlib
incompleto e hbnetio com filtro. modules.hbp de httpsrv tem glob de
cinco PRGs, uhttpdgd inclui outro projeto. Não deduzir composição,
flags ou exaustividade daí. Só hbmk2 decide o plano.

* Obrigatórios. utils/hbtest/hbtest.hbp, 13 PRGs e rt_miscc.c.
  N7 instalado no checkout, 13 aceitos, 59 dependências. product.collect
  após native_replay veta qualquer C original. hbtest.prg 147:4 deve
  levar ao objeto de rt_hvm.prg e, com testemunho próprio, a 52:11.
  tests/multifnc/multifnc.hbp com as flags do arquivo. N7 recusa
  linha 2, exclui 3/3. t0 e t1 oferecem p1. Não certificar conflito.
* extras/httpsrv/uhttpd.hbp, aplicativo de quatro PRGs, GT e pacotes
  externos. Manter mesmo se faltar hbnf. Reserva sem execução até SHA,
  contrib/hbformat/hbformat.hbp, biblioteca pequena, dois PRGs e HBX,
  distinguir construção de archive e ligação final. Reservas adicionais
  em caso de correção, contrib/hbhttpd e depois contrib/hbfoxpro.
  Outros descritores fora do painel dirigido por tipo e família.
* Confrontar arquivos, compilador oficial, parâmetros reais, objetos e
  ELF com controle sem instrumentação. Retirar elos um a um e restaurar.
  Mesmo ELF não identifica invocação. Omitir diagnósticos deve conservar
  fatos. Não usar gabaritos na instalação. Sem execução de aplicativos.
