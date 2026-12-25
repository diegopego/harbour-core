# Upstream 06 — A proveniência no fluxo real do compilador Harbour

**Decisão.** O perfil original e os perfis `-w2` e `-w3` de
`src/rtl/tgetlist.prg` passaram. A execução instrumentada preservou
o comportamento observável do Harbour oficial local nas três
configurações. A captura indexou todos os retornos do tipo
`HB_PP_TOKEN_KEYWORD` em cada perfil, com 75 ocorrências sem origem
física apurada. O caso com include ausente confirmou a abstenção
por falha de processamento. [Resultados por perfil](results/observations.json)

| Unidade e perfil | WARNINGLEVEL consultado | Status A/B/C | Stdout, stderr, PPO, PPT e C | Fluxo B/C | Keywords com origem / total |
| --- | ---: | --- | --- | --- | ---: |
| tgetlist original | 0 | 0/0/0 | Igualmente presentes, bytes iguais | 9.878 tokens + 1 NULL, iguais | 3.075 / 3.150 |
| tgetlist `-w2` | 2 | 0/0/0 | Igualmente presentes, bytes iguais | 9.878 tokens + 1 NULL, iguais | 3.075 / 3.150 |
| tgetlist `-w3` | 3 | 0/0/0 | Igualmente presentes, bytes iguais | 9.878 tokens + 1 NULL, iguais | 3.075 / 3.150 |
| Controle do limiar `-w2` | 2 | 0/0/0 | Bytes iguais | 9 tokens + 1 NULL, iguais | 3 / 3 |
| Controle do limiar `-w3` | 3 | 0/0/0 | Bytes iguais | 12 tokens + 1 NULL, iguais | 3 / 3 |
| Controle de include ausente | — | 1/1/1 | Diagnóstico F0029 igual, C ausente | 1 token, iguais | 0 / 0, falha |

A é o compilador local intacto. B registra os retornos e consultas
nativas. C acrescenta a proveniência. A igualdade com A cobre os
canais públicos medidos byte a byte, sem normalização. A comparação
do fluxo completo por ordem, tipo e valor é entre B e C, que
compartilham o ponto de captura e o serializador, mas são executáveis
distintos. O recorte vale para esta unidade, estes controles e o
build identificado. As origens sustentam vínculos no PP. Resolução
de símbolos, impacto de edição e completude física ficam fora da
evidência. [Base](BASE.md)

> Diego, no perfil original, o token `HBGetList` da sequência 7
> veio de `src/rtl/tgetlist.prg [2652,2661)`, por duas cópias do
> marcador `ClassName`. A inversa para esse intervalo encontra
> 66 retornos. A sequência 6, `_HB_CLASS`, veio por uma expansão
> literal de `include/hbclass.ch [10215,10224)` e é o único retorno
> atribuído a esse intervalo. Em ambos os casos, as 75 origens
> pendentes impedem afirmar que a inversa é exaustiva.
> [Consultas diretas e inversas](README.md)

## Contraste reproduzido e variação de perfil

A sonda externa de 02 repetiu o status 1 e o diagnóstico
`(118) Error: Error in #if expression`, em stdout. TSV, stderr, PPO
e PPT repetiram os hashes publicados em 05. A oficial sem `-w`
retornou 0, sem diagnósticos, com PPO e PPT diferentes dos da sonda
e idênticos aos da oficial de 05. Em `include/hbclass.ch:118`,
`#if __pragma( WARNINGLEVEL ) < 3` controla a definição interna
de `HB_CLS_NO_PARAMS_ERR`. Nenhum define foi injetado para contornar
esse teste. Os arquivos abertos, diretório, opções e hashes estão
registrados. [Contraste](results/observations.json) · [Condição](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbclass.ch#L116-L122)

O compilador reconhece `-w0` a `-w3`. O valor 1 anunciado pela
ajuda corresponde à opção `-w` sem número, conforme o parser de
opções. Sem a opção, o compilador inicializa o nível em 0, confirmado
pela única consulta efetiva em `hbclass.ch:118` no perfil original.
A mesma consulta retornou 2 e 3 nos outros perfis. Original e
`-w2` produziram os mesmos bytes em todos os canais, embora as
opções efetivas difiram. Em `-w3`, PPO passou de 39.005 a 38.998
bytes e PPT de 131.674 a 123.997. O C de 173.864 bytes e a sequência
completa de retornos mantiveram os hashes de `-w2`.
[Parser de opções](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/cmdcheck.c#L799-L807) · [Comparações](results/observations.json)

O PRG mínimo isolou o limiar. Com o mesmo executável e a mesma
expressão, a troca de `-w2` por `-w3` mudou `abaixo` para
`limiar`, com paridade A/B/C em cada rodada. A sonda antiga nesse
PRG repetiu o erro de expressão na linha 1. No código nativo,
`__pragma(WARNINGLEVEL)` chama `hb_pp_getCompilerSwitch` com
`w`. O callback retorna `iWarnings`. Sem callback, a resolução
local do PP cobre outras opções e a consulta de `w` fica sem
valor. Isso explica a falha da consulta da sonda. A coincidência
dos hashes de PPO/PPT da sonda no PRG real com os de `-w3` é uma
observação entre ambientes distintos. A sonda ainda retornou 1.
[Consulta no PP](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L4517-L4527) · [Callback](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c#L192-L204)

## Retornos, origens e consultas

`hb_compInitPP` instala os callbacks e carrega regras e defines
antes de o compilador abrir a unidade. `hb_pp_readRules` pode
consumir retornos na inicialização quando há regras de arquivo.
O evento de abertura da unidade delimita as duas fases. Houve zero
chamadas de `hb_pp_tokenGet` na inicialização dos perfis medidos.
Após `hb_pp_inFile`, o lexer `hb_comp_yylex` chama
`hb_pp_tokenGet`, inclusive nos consumos auxiliares. O patch
grava as consultas já efetuadas pelo PP na volta do callback, que
permanece o do compilador. O caminho nativo de alteração de opções
também fica intacto. [Inicialização](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c#L391-L426) · [Lexer](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/complex.c#L513-L542) · [Patch de observação](observe.patch)

A conferência entre B e C cobriu os 3.150 keywords de cada perfil
real, com zero faltas, extras ou duplicatas. As cadeias de identidade
foram verificadas com o validador de 05, inclusive duas raízes
predefinidas com vida útil de processo. Entre os 75 casos sem
coordenada em cada perfil, 32 retornos ficaram sem identidade e 43
tinham uma raiz sem coordenada física. As 3.075 origens atribuídas
passaram pela conferência de bytes na revisão do arquivo. Essa
contagem mede cobertura, sem taxa de precisão estimada para a
unidade real, que carece de gabarito físico independente. Os números
coincidiram com os da execução parcial de 05, mas a cobertura foi
medida contra os retornos completos desta execução. Concatenação,
CR interno e atribuição de símbolos ficaram fora da resolução.

A identidade da configuração inclui unidade, opções, consultas
efetivas, revisão, regras e hashes dos binários. O SHA-256
específico do arquivo fica na chave física. As consultas verificaram
revisão errada, perfil ausente, omissão de registro, ausência de
prova de paridade e falha real de include. Os QOut de survivor
voltaram às sequências 17 e 30 no índice publicado de 05. Como a
lógica das cadeias foi reutilizada, bastou essa regressão de consulta.
[Amostras e abstenções](results/observations.json)

## Reprodução e próximo ponto no código

Use `experiments/upstream-intelligence/06-compiler-pp/reproduce.sh`.
Duas áreas vazias produziram as mesmas observações e o mesmo
índice. Por perfil real, cada log de retornos ocupa 165.602 bytes.
A trilha de proveniência ocupa de 796.710 a 806.339 bytes, e a
serialização dos registros indexados, de 952.692 a 965.719 bytes.
O índice é reconstruído para a consulta e descartado na saída.
A unidade real foi compilada até C. [Comandos](README.md) · [Manifesto](results/repeat.json)

O menor próximo teste seria seguir um identificador de declaração
até a produção `Function` em `src/compiler/harbour.y`. A
produção distingue `FUNCTION` de `PROCEDURE` e passa nome,
escopo e tipo a `hb_compFunctionAdd` em `src/compiler/hbmain.c`,
que registra a função ou o procedimento via `hb_compRegisterFunc`.
Esse é um ponto concreto para comparar uma ocorrência do PP com
um papel semântico atribuído pela gramática.
[Produção Function](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/harbour.y#L329-L332) · [hb_compFunctionAdd](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/hbmain.c#L2220-L2249)

Configuração declarada pelo operador · GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes.
