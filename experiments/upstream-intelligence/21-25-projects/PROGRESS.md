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
