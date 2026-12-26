# Progresso · Ciclo 1

Configuração declarada pelo operador: GPT-6.2 Sol, Medium, Standard, sem subagentes.

## 21 · Abertura

Pergunta: a árvore permanente reproduz o Marco 20 e distingue as famílias do checkout? Dependências: base aprovada a392eeaca4aaf1228b682b391ded2b0fb2faf730 e toolchain local. Controles: regressão instalada, inventário sem duplicação, casos de desenvolvimento e reserva. Conclusão: perfil Make Core comparado a 112 PRGs, diagnóstico e inventário na CLI.

HEAD e referência local do fork conferiram com a base. A leitura de rede no sandbox falhou por DNS. O índice Git estava limpo. Instalação existente e artefatos ignorados foram localizados por leitura e preservados.

A primeira execução anterior à promoção de `20-operational-tooling/reproduce.sh --full` passou. Make Core 112/112, RTL 74/74, recorte anterior 62/62. Os seis totais canônicos do Core coincidiram com o Marco 20. Dois SETTLE, 32 construções/registros na consulta de classes e dois usos por wrapper C de Alert reproduzidos. SQLite 46.792.704 bytes, publicação Core com 74 reaproveitamentos em 1,686 s.

Resultado: **demonstrada**. A instalação da árvore promovida passou pelo oráculo operacional instalado, com os mesmos 112 PRGs e a mesma projeção numérica da base. O inventário incluiu PRG, CH, HBP, HBC, HBM, C e H. A checagem somou cada extensão entre famílias e exclusões. Hbmk2 está fora do PATH, mas existe no checkout. Os conjuntos foram fixados em GABARITOS.md. Evidência em results/21.json. Próxima ação: capturar receitas hbmk2 sem executar aplicações.

## 22 · Abertura

Anterior: e1c744a172. Pergunta: quais opções efetivas hbmk2 entrega ao compilador e quais ficam apenas planejadas? Dependências: binário local revisado pelo operador, headers oficiais, HBP/HBC/HBM e limites do observador. Controle: hbnf e hbtip com alvos distintos, alteração em configuração efêmera e perfil com ação externa. Conclusão: plano e invocação real distinguíveis, invalidação e recusa verificadas pela CLI.

Resultado: **demonstrada**, com uma omissão segura em hbtip. Hbnf 99/99. Hbtip 17/18, com dois HBC resolvidos e `-u+hbssl.ch` no planejamento. O primeiro teste projetava 18 aceites. A linha 47 de encqp.prg contém `#pragma -gc3`, gerando modalidade diferente da expectativa de argv. Preservada a recusa «modalidade de emissão incompatível». Um HBP com plugin foi descoberto passivamente e recusado antes de executar hbmk2. A edição de mode.hbc mudou de FirstChoice para SecondChoice, com stale antes do update e a definição original acessível no histórico. O trace, as invocações validadas e a recusa estão em results/22.json. Reprodução: `./experiments/upstream-intelligence/21-25-projects/reproduce.sh 22`.

As primeiras sondagens do espelho identificaram dois requisitos do hbmk2 local: prefixo com include/hbvm.h para autodetecção e -L antes do HBP para influenciar a busca de HBC. O binário nasceu do build anterior local. Nenhuma construção de hbmk2 foi necessária. Próxima ação: ampliar para o lote de contrib e consumidores isolados.

## 23 · Abertura

Anterior: 64813c0346. Pergunta: quais bibliotecas do inventário têm receita verificável e como inspecionar o consumidor sem misturar símbolos? Dependências: CLI da etapa 22, HBCs revisados e perfis independentes. Controles: hbnf, hbtip, hbhttpd com e sem hbssl, hbmisc e exemplo hbnf. Conclusão: lote conserva recusas e exclusões, duas consultas positivas, relação consumidor–pacote com nível de prova e isolamento de atualização.

Resultado: **demonstrada no recorte de replay**. Lote contrib: 74 HBP, 14 com PRGs aceitos, 59 recusas por projeto e uma biblioteca de reserva excluída. Houve 301 PRGs candidatos somados por projeto, 146 selecionados/tentados/aceitos, 155 excluídos, 39 CHs físicos somados por perfil e 77 participações. Em perfis explícitos, hbnf 99/99, hbmisc 12/12 e hbhttpd 3/3. Cada consulta de definição ficou na coordenada fixada. Sem HBC oferecido, hbhttpd recusou a preparação por ausência de hbssl.hbc. O perfil consumidor Linux processou hbtip.hbc e hbunix.hbc. Seu outro perfil processou hbnf.hbc. A chamada ft_GCD é observada e fica sem destino interprojeto provado. A primeira variante com `?` permaneceu como omissão documentada. Dois Main de raízes independentes têm IDs distintos. Editar o consumidor preservou o snapshot corrente da biblioteca e o update desta reutilizou 99 gerações.

Todos os caminhos, recusas e contagens estão em results/23.json. A primeira sondagem de planejamento de hbblink já confirmou a existência de uma linha Harbour, sem coleta semântica. O oráculo reservado de catálogo fica para a etapa 24. Reprodução: `./experiments/upstream-intelligence/21-25-projects/reproduce.sh 23`.

## 24 · Abertura

Anterior: ff09c1c42c. Pergunta: quais utilitários, testes e exemplos são navegáveis sem executar seus programas? Dependências: receitas oficiais, perfis diretos explícitos e oráculos reservados. Controles: hbtest, hbmk2, hbi18n, cls, clasinh, dupvars e exemplo TIP. Reserva: hbblink e clsdata/clsscope/clsccast. Conclusão: primeira tentativa reservada preservada, inversa e localização positivas, Main isolado, CH compartilhado e recusa classificada.

Resultado: **demonstrada**. Hbtest 13/13 com definição Main_MATH em rt_math.prg:52 e inversa em hbtest.prg:149. Hbi18n 1/1. A receita de hbmk2 foi recusada ao revisar pkg_dynl.hbm:4, embora o PRG tenha sido aceito com uma receita direta e dois defines explícitos. Esse controle não equivale ao build do utilitário. Cls e clasinh 2/2 em perfis independentes, com Main distintos e impacto de hbclass.ch nos dois. Dupvars recusado com E0003 na linha 7. Base64, URL e MimeType de TIP foram aceitos separadamente por receita direta. Os três têm cobertura parcial.

A primeira tentativa reservada está em results/24-first.json: hbblink 1/1, BliDbgHan na linha 87, três testes de classe 3/3. Clsdata não abriu CH e os outros dois abriram hbclass.ch. O ensaio completo repetiu os aceites. Nenhum programa foi executado.

Classificação observada no ciclo: ambiente, busca de hbssl.hbc sem o pacote oferecido; receita, HBM auxiliar de hbmk2 fora do gate; fonte, duplicação local em dupvars; suporte, HBP sem PRG elegível; observador, emissão alterada por pragma e perda de posição em expansão de `?`. Evidência em results/24.json e results/23.json. Reprodução: `./experiments/upstream-intelligence/21-25-projects/reproduce.sh 24` e `24-reserved`. Próxima ação: validar uma aplicação externa de ponta a ponta.

## 25 · Abertura

Anterior: 8c12ddb730. Pergunta: um desenvolvedor consegue abrir, consultar e atualizar uma aplicação independente pela CLI instalada? Dependências: prefixo e estado privados, dois PRGs próprios, dois HBP, CH próprio, hbnf.hbc do checkout. Controles: atualização a quente, dois processos de consulta, mudança de PRG/CH/HBC, renomeação, remoção, perfil ambíguo, unidade órfã e integridade. Conclusão: roteiro copiável, projeção canônica em duas áreas limpas, regressão integrada, relatório consolidado e publicação apenas do branch autorizado.

A primeira rodada externa passou. Na regressão de fechamento, o oráculo de interrupção encontrou alteração no retorno interno de workspace.recipes. A assinatura de três valores foi restaurada para receitas herdadas. A reprodução histórica exigiu seu próprio prefixo mktemp hb-up19, agora escolhido pelo reprodutor. Ambas as regressões foram reiniciadas com essas correções.

Resultado: **demonstrada**. Três instalações privadas em áreas limpas produziram a mesma projeção externa. A fixture contou três PRGs, dois selecionados e um órfão excluído. O replay sem mudanças reaproveitou dois. A edição de PRG recolheu somente worker.prg, e a de CH recolheu somente main.prg. Mudanças no HBC e na lista do HBP recolheram de novo as gerações do perfil. A renomeação atualizou a definição, a remoção conservou a chamada sem destino, a seleção ambígua devolveu as opções e a história preservou a localização inicial. SQLite íntegro nos dois controles.

Após restaurar a interface de recipes e o prefixo histórico, passaram a regressão instalada 21, a regressão histórica com 18 receitas e as etapas 22, 23 e 24 no runtime final. Incluídas projeções de aceites, recusas, isolamento, vínculo local e comparação com a base. A última revisão do lote distingue explicitamente cinco planos sem PRG dos diagnósticos de receita. A execução externa e as regressões consolidadas estão em results/25.json. A publicação será verificada após o commit do relatório.
