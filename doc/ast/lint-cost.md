# D1 — Onde executar uma regra de diagnóstico

## Decisão proposta

Manter a primeira regra oficial como módulo C versionado, testado e
distribuído com o compilador. Executá-la no mesmo processo. A gramática e
o PP publicam fatos de forma seletiva. A regra decide se o projeto quer
um diagnóstico. O desenvolvedor da aplicação pode usar o mesmo contrato
em um bloco Harbour quando a VM estiver disponível. Reservar processos
externos para extensões que precisem de isolamento ou já operem como
serviços. Um processo separado, por si só, não constitui uma sandbox.

Este ensaio mede um protótipo no fork. Não introduz um aviso ativo no
Harbour convencional, uma API pública ou uma nova dependência da VM no
executável habitual.

## Regra e teste de independência

Ao reconhecer uma atribuição, sinalizar a grafia física `=` e aceitar
`:=`. O operador de comparação `=` e a igualdade exata `==` não geram o
evento de atribuição. O PP registra arquivo, linha e coluna em bytes
para os dois operadores escritos literalmente. A gramática fornece o
papel. O diagnóstico aponta para a grafia física, inclusive quando vem
do arquivo business.ch e a chamada passa por outra regra em payments.prg.
O exemplo não tenta determinar se uma alteração nesse CH seria segura
para todos os consumidores.

Um teste externo à implementação detectou uma omissão comum aos quatro
modos. A primeira versão observava ExprEqual e ExprAssign. Em
`FOR n = 1 TO 2` o parser usa ForAssign em ForNext. Todos os modos
concordaram incorretamente em zero eventos. A correção em harbour.y
fez os quatro reconhecerem os dois laços de controle e apontarem o
primeiro. Isso é uma lacuna na emissão do fato. Um linter no mesmo
executável também a herdaria.

Manter casos de intenção independente com local e quantidade esperados.
Testar novas formas sintáticas, comandos aninhados, perfis condicionais
e grafias criadas pelo PP. Um identificador de origem zero conta como
desconhecido, sem autorizar correção. Esse contador só cobre eventos
emitidos. Uma produção nunca observada pode passar despercebida.
Comparar o inventário dos eventos também com os pontos de geração de
atribuição e revisar mudanças na gramática antes de tornar a regra
bloqueante. Não usar a equivalência dos HRBs como prova da completude
dos diagnósticos.

## Como repetir

No Linux x86-64, com GCC e o checkout já construído, executar na raiz
em uma cópia confiável. A descoberta dos projetos invoca hbmk2.

    sh tests/ast/lint/run.sh 11

O script imprime o diretório temporário que contém times.json e os
binários. Usa os mesmos fontes com GCC -O2 e a mesma VM hospedeira.
Compila as fontes do hbtest para C com o módulo ativo, liga o programa
e o executa. Os testes seguintes comparam os HRBs finais de cada modo
com o compilador comum e os diagnósticos de cada rodada entre os quatro
modos. Os dados de referência são os seis projetos da seção 71 do
[diário](identity.md) e um PRG sintético com 10 mil atribuições.

| Modo | Trabalho medido |
|---|---|
| plain | Compilador sem a instrumentação de lint |
| wide | Instrumentação desligada, token de 72 bytes com campos de rastreamento adicionais |
| off | Instrumentação desligada, token de 48 bytes, mesmo tamanho do controle plain nesta máquina |
| facts | Captura de origens e atribuições sem política de aviso |
| direct | Decisão direta na rotina do compilador que recebe a atribuição |
| module | Chamada por ponteiro a uma função C em outra unidade de compilação |
| block | Chamada de um bloco Harbour dentro da VM hospedeira |
| worker | Mesmo bloco em processo Harbour persistente com lotes por PRG via socket local |

O modo worker envia um byte por grafia e recebe um byte por decisão.
O pai preserva as posições. As regras não leem nem interpretam o PRG.
O transporte é privado ao ensaio. O caso anterior com exportação de
toda a árvore em JSON mede outro volume de dados e outra forma de
inicialização. Não se pode atribuir aquele custo somente à fronteira do
processo.

Cada tempo inclui hb_compMainExt, a emissão de HRB e a decisão da regra,
inclusive a espera pelo processo externo. A VM já está iniciada. A rodada
de aquecimento é descartada. Montar a lista final para o relatório,
liberar a tabela de origens e gravar JSON ficam fora do cronômetro.
Os seis modos da mesma compilação experimental se alternam em ordem
pseudoaleatória. Os controles plain e wide rodam em lotes próprios,
sujeitos a variação entre processos. O teste compara uma regra simples.
Não mede a latência de abrir uma IDE nem o custo de um pacote de regras.

O driver usa o campo cargo exclusivamente para o ensaio e descarta
resultados de compilações com erro. Antes de incorporar uma API estável,
usar um contexto dedicado, respeitar outros consumidores de cargo,
definir tratamento de falhas, limites para extensões e validar a
regeneração de harbour.yyc. O Bison não estava disponível neste ambiente.
A versão gerada foi sincronizada manualmente e compilada nos testes.

## Resultado do piloto

Onze rodadas medidas por projeto. Para cada modo, somar os seis tempos
da mesma rodada e calcular a mediana das onze somas. A faixa é o mínimo
e o máximo das somas. Os projetos foram executados separadamente.
[Tempos por projeto, em milissegundos](lint-times.json).

| Modo | Mediana dos 74 PRGs (ms) | Faixa (ms) | PRG com 10 mil atribuições (ms) |
|---|---:|---:|---:|
| plain | 479,05 | 468,19–499,29 | 25,26 |
| wide | 525,61 | 511,30–554,03 | 25,96 |
| off | 522,91 | 491,60–544,98 | 23,93 |
| facts | 522,83 | 487,71–552,17 | 26,30 |
| direct | 513,57 | 486,06–591,54 | 25,68 |
| module | 513,98 | 484,36–568,64 | 25,96 |
| block | 521,91 | 495,37–550,98 | 26,59 |
| worker | 524,50 | 493,46–562,80 | 26,56 |

O módulo C ficou a 0,41 ms da decisão direta. A dispersão impede
atribuir vantagem de velocidade a qualquer um dos dois. O worker foi
competitivo para essa mensagem de um byte por operação, com a VM já
aquecida. A escolha do módulo C se apoia na simplicidade de distribuição,
no uso direto das estruturas do compilador e na manutenção conjunta.

A diferença de 9,2% entre off e plain merece investigação antes de
habilitar o mecanismo em builds comuns. Estes controles usaram binários e
lotes distintos. Não se pode atribuir toda a diferença a uma instrução,
à regra ou ao tamanho do token. No teste, um identificador de 32 bits
coube nos bytes de alinhamento do token. A próxima medição deve alternar
os próprios binários e isolar inicialização, clonagem no PP e lexer.
No build convencional sem HB_LINT_TEST o objeto do parser compilado
com GCC -O2 foi idêntico ao anterior.

A loja, hbtip, hbhttpd, hbxlsxml, uhttpd e xhb expuseram respectivamente
4, 1.250, 471, 343, 609 e 1.970 eventos com origem conhecida. Nenhum dos
4.647 eventos usou atribuição por igual simples. Todos os HRBs comparados
coincidiram. Os 5.033 testes do hbtest recompilado com module passaram.
No arquivo sintético os quatro caminhos reportaram as mesmas 5.000
ocorrências. A regra serve de instrumento de medição. A amostra não
justifica torná-la obrigatória. A comparação de strings tem uma proposta
própria no [backlog](diagnostics-agents.md).
