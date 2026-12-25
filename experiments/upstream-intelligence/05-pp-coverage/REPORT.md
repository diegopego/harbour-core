# Upstream 05 — Quando o Codex pode confiar em uma consulta inversa?

Para `survivor.prg [66,70)`, o Upstream 04 respondeu `covered` com
zero vínculos. O fluxo oficial já entregava aquele `QOut` na
sequência 17. O índice geral recuperou esse vínculo e também o
segundo `QOut`, na sequência 30, de `[91,95)`. Substituir cada
intervalo por `OutStd` em uma execução isolada mudou só a sequência
prevista entre os identificadores entregues. O Harbour compilou as
duas variantes e produziu o mesmo PPO e PPT que a sonda oficial de
cada variante. [Prova inicial](results/initial.json) · [Consultas e mutações](results/observations.json)

> Diego, na configuração `survivor`, o primeiro `QOut` de
> `survivor.prg`, SHA-256
> `4520bfabc7e8025e2955bb3fa3cda03ea6f3a74c955464a0bfd547fa756f6f16`,
> chegou à sequência 17. Encontrei um vínculo comprovado para
> `[66,70)`. Duas das 40 ocorrências dessa configuração ficaram
> sem origem e podem esconder vínculos. Para um intervalo sem
> evidência de entrada, a resposta é cobertura insuficiente.

## Enumeração e proveniência

O cliente público de 02 serializa `HB_PP_TOKEN_TYPE(item->type)`
antes de avançar `hb_pp_tokenGet`. O código 21 vem de
`HB_PP_TOKEN_KEYWORD` no cabeçalho oficial, conferido por compilação.
O conjunto inclui nomes, palavras reservadas e tokens sintéticos
que o PP entrega com esse tipo. A origem segue os IDs e as arestas de
cópia e literal da sonda. Cada registro conserva os bytes e a ordem
das arestas, e a configuração fornece unidade, perfil e revisão.
As coordenadas usam o caminho relativo completo, o hash do arquivo
e a comparação dos bytes do intervalo com o retorno. O coletor lê
cada arquivo uma vez por configuração. Também verificamos um
identificador de duas ocorrências criado após congelar o coletor.
[Código](collect.py) · [Índice](results/index.json)

| Universo executado | Nativos | Indexados | Com intervalo conferido | Sem origem | Bytes da trilha |
| --- | ---: | ---: | ---: | ---: | ---: |
| Matriz de 14 configurações | 567 | 567 | 535 | 32 | 52.256 |
| Twice, cadeia, identificador novo, buffer e erro | 94 | 94 | 88 | 6 | 8.000 |
| Amostra parcial do Core | 3.150 | 3.150 | 3.075 | 75 | 797.501 |

Todas as projeções coincidiram por sequência, tipo e valor, com zero
faltas, extras ou duplicatas. A sonda instrumentada e a oficial
também coincidiram em TSV público, PPO, PPT, diagnósticos e status.
A tabela mede completude dos retornos realmente entregues. A
conferência dos bytes sustenta a atribuição da trilha sem estimar
a taxa de correção física para posições sem gabarito. Os dados dão
totais, tamanhos, status e interrupções por configuração.
[Dados por configuração](results/observations.json)

O gabarito de regressão confirmou, separadamente, as 31 origens de
04 e três abstenções nas 34 posições. Reexecutamos as 41 mutações
da matriz e as três de twice, com o PP, compilador e execução
independentes da ligação instrumentada. O teste de omissão removeu
a sequência 17 da cópia do índice. A validação detectou a falta
(39 em vez de 40) e a CLI saiu com status 2 antes de responder.
[Regressão e omissão](results/observations.json)

## Cadeias e cobertura de consulta

Em `chain.ch [30,34)`, o literal `Tick` ganhou uma aresta de
literal na expansão de `ORIGIN` e uma aresta de cópia pelo marcador
`expr` de `WRAP`. Chegou à sequência 20. O `Tick` direto e de
mesma grafia veio de `chain.prg [80,84)` e chegou à sequência 25.
O programa base produziu `TT`. Trocar o literal produziu `LT`.
Trocar a origem direta produziu `TL`. A fixture moveu as funções
de controle para depois de `Main` após o compilador rejeitar a
posição inicial da declaração `STATIC`.
[Fixture](fixtures/chain.prg) · [Cadeias e mutações](results/observations.json)

Os dois `Tick` de survivor chegaram às sequências 20 (PRG) e 24
(CH). Em twice, a origem do CH tem dois vínculos (24 e 34). Os dois
argumentos no PRG são independentes (20 e 30). O argumento de A com
`REPEAT` tem dois vínculos (21 e 27). Nos dois perfis de cada
unidade, o ramo ativo de `profile.ch` tem um vínculo e o intervalo
do outro ramo tem zero observado com lacunas declaradas. As edições
isoladas de 04 confirmaram a diferença entre os perfis.
[Consultas](results/observations.json)

Em nested, o lexer observou o fragmento `Left` e a inversa mostrou
zero vínculos atribuídos com lacunas. A sequência 19 contém
`LeftHit` após concatenação e perdeu a identidade. As mutações de
04 mostram impacto no resultado ao editar o fragmento. Em
cr-interno, a sequência 22 conserva uma cópia mas perdeu a
coordenada, e a consulta física retorna insuficiência. A CLI também
distinguiu caminho incorreto, hash antigo, intervalo parcial,
intervalo fora do arquivo, arquivo lido sem evidência do intervalo,
buffer, falha de include e configuração ou sequência ausentes.
[Controles negativos](results/observations.json)

## Amostra real e decisão

Escolhemos `src/rtl/tgetlist.prg` antes da medição por ser uma
unidade RTL versionada. Lemos o PRG diretamente do checkout, com
regras embutidas, includes de `include/` e sem defines adicionais.
A sonda pública chegou a 9.878 tokens, incluindo 3.150 ocorrências
do tipo indexado, e saiu com status 1. A expressão em
`include/hbclass.ch:118` consulta `__pragma(WARNINGLEVEL)`. A sonda
de 02 deixa o callback de opções vazio. O compilador local dispõe
desse callback, retornou status 0 e gerou PPO e PPT diferentes. A
amostra pública ficou parcial e a CLI se abstém para essa
configuração. O programa real foi apenas pré-processado e compilado.
[Arquivos lidos e diagnóstico](results/observations.json) · [Callback oficial](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c#L389-L403)

Ainda na amostra real, a validação de 04 recusou a trilha sem a marca
de tempo de vida de duas raízes de regras embutidas. Um evento na
sonda externa expôs `HB_PP_TOKEN_ISPREDEF` no ponto do clone. Essas
raízes ficam válidas até o fim do processo e seguem sem coordenada.
A sonda com o evento manteve paridade pública com as outras duas.
As fixtures usaram a sonda de 04 sem o patch novo.
[Patch](predefined.patch) · [Amostras](results/observations.json)

O teste sustenta enumerar identificadores desconhecidos de antemão
e separar vínculos recuperados, zero observado e falta de evidência.
As perguntas ficam no PP e nas configurações medidas. O menor
próximo teste é expor `hb_pp_tokenGet` após a inicialização real do
compilador e repetir só `tgetlist.prg` com o mesmo nível de aviso.
Concatenação com origem composta e coordenadas após CR interno
ficam em aberto. Duas reproduções integrais em áreas vazias
produziram o mesmo JSON. Os volumes medidos descrevem esta amostra.
[Repetição](results/repeat.json)

Configuração declarada pelo operador — GPT-6.2 Sol, esforço Medium,
velocidade Standard, sem subagentes. O commit separado da especificação
na raiz segue a última instrução de Diego. A cópia em `SPEC.md`
preserva os mesmos bytes. [Base e proveniência](BASE.md)
