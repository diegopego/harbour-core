# Revisão focal do Spike 03 · 24/12/2026

**B segue como padrão para consultas e prévias assistidas. C acrescenta
um vínculo demonstrado no caso de proveniência composta.** Os cinco
conjuntos de candidatos de B e os quatro de C bateram com o oráculo.
Quando a ordem de N3 e N3dead foi invertida, o vínculo demonstrado de C
acompanhou a chamada emitida. A projeção externa e reversível economizou
14.009 bytes em 47 requisições, incluindo as requisições e os metadados.
A cobertura de renomeação pública continua limitada pelo contraexemplo E9.
[Relatório original](REPORT.md) · [Resultados novos](results/review/)

## O que se sabia antes da revisão

Reproduzi o benchmark de `82d4aa4bc840a4c655d8a879caae09566385accc`
com build novo em árvore privada a partir de
`d91a5b913ce46a6aa37274e9e31f2e374cfb1f02`. Os totais e as linhas do
benchmark original coincidiram exatamente com os publicados. Usei Linux
x86-64 7.0.0-44, GCC 13.3.0, Bison 3.8.2, Python 3.12.3 e o
`reproduce.sh` com `JOBS=12`. A preparação regenerou o parser,
desativou contribuições e o build dinâmico e passou nos 5.033 testes
`hbtest`, nas suítes de B/C, no replay de 19 requisições e nos controles
nativos e E9. Os perfis e as opções de cada HBP constam da nova matriz.
[Oráculo anterior](EXPERIMENTS.md) · [Matriz histórica](results/measurements.json)

Em `differential()`, a presença de `target` levava à comparação da
tupla módulo, escopo e nome. O caminho de `candidate` ou `ambiguous`
só contava o rótulo. Além disso, o filtro descartava usos cujo nome
divergisse do oráculo. A trilha A projeto confrontava o módulo e
selecionava previamente pelo nome, sem testar o escopo. O replay
comparava o JSON completo da resposta B registrada com o JSON da nova
execução, trocando IDs temporários e cursores. Ele conferia estabilidade
e preservava os destinos gravados, inclusive a declaração pública
`service.prg:1:11` de E1 nas respostas 2 e 6, sem um oráculo
independente para validar essa declaração. [Avaliador original](measure.py#L310) ·
[Replay](replay.py#L32) · [Sessão registrada](results/session.jsonl)

| Caso | Checagem anterior em `test_query.py` |
| --- | --- |
| E1 | Rótulo candidato, emissão desconhecida e presença de `callToken` só em C. A paginação conferia totais e ausência de repetição de IDs. |
| E3 | Conjunto de destinos `service.prg/public/WORKER` e `other.prg/static/WORKER`. |
| E4 | Duas ocorrências distintas para `service.prg/public/WORKER`. O overlay mudou ambas para `SPARE` e a base manteve `WORKER`. |
| E11 | Tuplas completas para `service.prg/public/WORKER` no perfil padrão e `variant.prg/static/WORKER` com `-DOWN_WORKER`. |
| N1 | Na chamada eliminada, apenas o escopo da primeira hipótese. Na chamada emitida local, tupla completa para `local.prg/static/WORKER`. O teste direto da pública em `public.prg` ficava a cargo do benchmark. |
| N2 | Emissão desconhecida e rótulo candidato. O identificador de captura potencial tinha resolução desconhecida. |
| N3 | Fragmentos `WORK` e `ER`. B conferia rótulo e emissão desconhecida. C conferia emissão e a tupla `local.prg/static/WORKER`. |
| N3dead | Rótulo, emissão desconhecida e origem do fragmento distinta de N3 em B/C. |
| E9 | O benchmark comparava o destino quando ligado. O controle dinâmico separado executava, renomeava e desfazia no programa mínimo. |

[Teste original de E1–E4](test_query.py#L117) ·
[Perfis](test_query.py#L187) · [N1–N3](test_query.py#L227) · [E9](measure.py#L169)

## Sensibilidade do avaliador

Injetei cópias da resposta real de E1 B no avaliador publicado antes de
introduzir a regra nova. Cada mutação preservou a origem, o perfil e o
rótulo `candidate`. Todas produziram a mesma contagem anterior de um
candidato. A regra nova revelou a diferença em cada caso.
[Teste e injeção](review_legacy.py) · [Respostas e vereditos](results/review/mutations.json)

| Mutação em memória | Avaliador original | Avaliador corrigido |
| --- | --- | --- |
| Módulo `service.prg` → `other.prg` | 1 candidato | Destino esperado ausente |
| Escopo `public` → `static` | 1 candidato | Destino esperado ausente |
| Nome `WORKER` → `SPARE` | 1 candidato | Destino esperado ausente |
| Lista de candidatos vazia | 1 candidato | Candidato vazio |
| Alvo correto mais um indevido | 1 candidato | Esperado entre alternativas |

A avaliação nova reutiliza os 13 grupos de `measure.ORACLE`, com
multiplicidade 2 no E4 e denominador 14. Cada perfil e origem consultados
são checados. Os intervalos esperados vêm dos bytes das fixtures,
inclusive os dois fragmentos para N3/N3dead. O conjunto admissível
compara módulo, escopo, nome e posição da declaração. O teste em
memória com ambiguidade legítima declara dois destinos admissíveis
antes de avaliar a resposta e exige que o conjunto seja preservado.
Um candidato exato conserva seu estatuto de hipótese. Os vereditos
independem da ordem dos eventos ou dos candidatos. Um nome inesperado
na origem fica registrado como ocorrência extra e a ausência esperada
é contabilizada. As observações sem âncora física continuam fora do
denominador, como na medição original. [Avaliador](review.py) ·
[Dados por ocorrência](results/review/candidates.json)

| Variante | Localizadas / 14 | Vínculo correto | Vínculo errado | Candidato exato | Esperado entre alternativas | Esperado ausente | Candidato vazio | Ocorrência ausente | Ocorrência extra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A sessão | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| A projeto | 12 | 0 | 0 | 12 | 0 | 0 | 0 | 2 | 0 |
| B | 14 | 9 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| C | 14 | 10 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |

Foram conferidas **9 respostas candidatas de B/C**. Quatro ocorrências
são candidatas nas duas variantes e N3 é candidata apenas em B. A
reavaliação também conferiu os 12 candidatos de A projeto. O defeito
encontrado estava no avaliador. As respostas reais deste recorte
dispensaram correção do resolvedor ou do compilador.

## Inversão das expansões

Troquei as duas linhas adjacentes em cópia privada de `local.prg`.
Recalculei os bytes a partir de `JOINCALL` e `JOINFN` e consultei os
dois fragmentos de cada expansão. As duas consultas de cada par
recuperaram a mesma ocorrência. Para cada entrada, comparei HRB byte a
byte, stdout e stderr do compilador e o stream de eventos comum após
filtrar apenas `earlyCall` e `callToken` de C. Os controles nativos
usaram as opções do HBP e `-w3 -q0 -gh`, com os mesmos includes.
[Posições, hashes e diagnósticos](results/review/order.json)

| Entrada | Localização | B | C |
| --- | --- | --- | --- |
| N3 original | `JOINCALL`, linha 13 | Candidato estático, emissão desconhecida | Estática `local.prg/WORKER`, emissão demonstrada |
| N3dead original | `JOINFN`, linha 12 | Candidato estático, emissão desconhecida | Candidato estático, emissão desconhecida |
| N3 invertida | `JOINCALL`, linha 12 | Candidato estático, emissão desconhecida | Estática `local.prg/WORKER`, emissão demonstrada |
| N3dead invertida | `JOINFN`, linha 13 | Candidato estático, emissão desconhecida | Candidato estático, emissão desconhecida |

A mudança de ordem não trocou as associações. A linha da declaração
e suas coordenadas permaneceram as mesmas e a evidência C ligou o
fragmento ao uso por nó na mesma unidade. No controle E1, ambas as
variantes mantiveram a pública como hipótese, com emissão desconhecida.
Em E11, B e C confirmaram a pública no perfil padrão e a estática no
perfil `own-worker`. Houve paridade B/C em cada entrada comparada.
A inversão tem seu próprio HRB. O teste de paridade compara compiladores
na mesma entrada.

## Projeção externa e custo

A projeção atua sobre respostas registradas e recupera todos os campos
originais. Um cabeçalho por sessão inclui invariantes repetidas
`limits` e `compilerRevision` e uma tabela de estruturas repetidas.
Versão, perfil e validade permanecem na resposta em que se aplicam.
As âncoras na tabela mantêm seu snapshot. A reconstrução compara o
JSON integral e exercita também a paginação, as duas versões da
edição, a troca de perfil na mesma origem, avisos de alcance e a
emissão desconhecida. As sessões extras incluem diagnóstico real
`E0020` no snapshot inválido, leitura separada do snapshot válido e
o aviso `W0032` em uma cópia do HBP com `-w3`.
Um teste em memória mantém invariantes divergentes nas próprias
respostas e verifica o cálculo UTF-8 com texto acentuado.
[Projeção e verificações](review_compact.py) · [Sessão B](results/review/additional-B.jsonl) ·
[Sessão C](results/review/additional-C.jsonl)

| Sessão | Requisições | Bytes das requisições | Metadados compactos | Total original | Total compacto | Economia |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Replay do cenário histórico, nova execução | 19 | 2.230 | 1.389 | 16.347 | 10.867 | 5.480 |
| Consultas adicionais B | 14 | 1.384 | 1.142 | 13.519 | 9.186 | 4.333 |
| Consultas adicionais C | 14 | 1.384 | 1.325 | 13.943 | 9.747 | 4.196 |
| Total | 47 | 4.998 | 3.856 | 43.809 | 29.800 | 14.009 |

A economia total foi **31,98%**. Apenas compactar a serialização UTF-8,
sem tabela, daria 40.725 bytes. A estrutura compartilhada economizou
mais 10.925 bytes sobre essa base. Os números incluem newline, cabeçalhos
e consultas auxiliares, com as requisições idênticas nas duas colunas.
Os IDs e caminhos absolutos da execução influenciam o tamanho exato.
A projeção em lote conhece de antemão o conjunto de respostas. Um
cliente que receba o lote pode transmitir menos texto, mas precisa
resolver as referências da tabela. A sessão mediu bytes no cliente.
Consumo efetivo de contexto, tokens, créditos, latência interativa do
formato projetado e comportamento em projetos maiores ficaram sem
medição. A API JSONL original e o compilador permanecem como estavam.
[Detalhamento de bytes](results/review/compact.json)

## Reprodução

Execute a partir da raiz do checkout. Resultados de uma rodada nova
ficam separados do histórico versionado.

```bash
kit=experiments/code-intelligence/spike-03
work=$(mktemp -d /tmp/harbour-spike03-review.XXXXXX)
out="$work/review"
JOBS=12 bash "$kit/reproduce.sh" "$work"
python3 -B "$kit/review.py" "$work" "$out"
python3 -B "$kit/review_compact.py" "$work" "$out"
```

A revisão não repetiu upstream, outras plataformas, a matriz de escala
ou uma ordem de PP além do original e da inversão adjacente. O objetivo
era testar a afirmação do recorte publicado com o mesmo compilador,
preservar as medições anteriores e medir o formato externo em sessões
reproduzíveis. Uma conclusão sobre outros tipos de PP ou sobre custo
para o modelo exigiria medições próprias.
