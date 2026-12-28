# HBCI · Ciclo 11 · Propostas revisáveis

A consulta instalada identificou **11 posições em Alert e quatro em ADir**. A primeira seleção é o parâmetro formal cColorNorm com vínculo local. A segunda é o LOCAL nDirLen. As duas prévias estão disponíveis em [diff de Alert](results/cNormal.diff), [diff de ADir](results/nEntries.diff) e [JSON com decisões, hashes, sessões e tempos](results/review.json). Os programas reais permaneceram intactos. git apply --check aceitou os dois diffs.

Base bfaf8eda91281200baa729affd0717355e7798b9 confirmada em diegopego/harbour-core. Destino experiment/hbci-71-75-refactor. Diego informou GPT-6.3 Astra, Light, Standard e esclareceu Astra Light no Ciclo 10. Dados declarados, sem validação independente. Sem subagentes. O primeiro commit 6b49e7838d contém os dois documentos com o mesmo blob c936eafcbbca0d2634de9a5276aa083b08f3995c. O segundo incorpora 26 arquivos documentais de b0467353c01fce747ce890352776cfa38faff192 sem mesclar histórico. [Decisões, exclusões e correspondência](DECISIONS.md).

## Aceite

| Etapa | Resultado | Evidência e limite |
|---|---|---|
| 71 | Completo no recorte | Alert 28 coluna 37, [785,795), inclui duas ocorrências na linha 53 e duas na 60. Nenhuma em hb_Alert. ADir 52 coluna 10. Recompilação de controle apenas em fixture |
| 72 | Completo no recorte | Colisão com cColorHigh, captura, macro dinâmica, perfil ausente, posição de uso e coluna inválida recusados. nTotal fica ocupado sem C53. Não certifica todos os perfis |
| 73 | Completo no recorte | Twice com chamada e referência. Unused com referência sem chamada. Alteração posterior invalida as duas. HitTest real em achoice.prg 563 recusada pela presença de origens indiretas na unidade |
| 74 | Parcial | Regra, disparos e consumidores distintos, troca de CH transitivo e reuso conferidos. Edição de regra recusada mesmo com ambos os consumidores. Inventário completo de terceiros depende do projeto |
| 75 | Completo no recorte | Três aplicações privadas, três reversões após escrita, seis execuções ST, comparação de relações e dupla consulta instalada. Descoberta independente pendente e sem garantia de equivalência geral |

## Perfis e validade

| Receita | Universo | Constatação |
|---|---|---|
| rtl11, PRG direto gc0 com include | 3/3 | Alert e ADir em revisão, STATIC HitTest recusada. A recusa conservadora não atribui a HitTest toda origem indireta da unidade |
| nTotal, DoubleIt, Dormant, PRG individual gc0 | 1/1 em cada | Após a troca, 6, 16 e 16 relações normalizadas iguais. Após erro E0020, 0/1 em cada e snapshot 4 consultável historicamente |
| block, macro, shadow | 1/1 em cada | Proposta recusada em programa compilável. shadow usa -undef:HB_COMPAT_C53 |
| direct / alternate | 2/2 em cada | APPLY em LeftSide e RightSide, alvos TWICE/FIXED e OTHER/FIXED. Após a edição TWICE passa a THIRD apenas no primeiro perfil. Duas unidades recolhidas por perfil |
| subset | 1/1 configurada, 1/2 necessárias | RightSide ausente. Após atualização de direct reutiliza a geração válida de LeftSide. Sem autorização para editar o cabeçalho |
| Execução de controle | hbmk2, gtcgi, um PRG por produto | Antes e depois, saída com 42, string e dois tipos de referência preservados nos respectivos casos. Receita distinta do índice direto |

O include bridge.ch leva a shared.ch. O PP registra instalação, remoção, reinstalação, expansão e liberação de ROUTE. APPLY passa por STEP e ROUTE. O intervalo da regra [189,194) difere dos disparos [75,80) e [95,100) nos dois PRGs. Uma mudança no disparo afeta a entrada local. Mudar a definição pode atingir todos os consumidores. A edição controlada da dependência para invalidar o índice foi feita apenas na cópia privada das fixtures. Não há composição de propostas entre perfis.

O trabalho usa A para posição, vínculos, proveniência, atualidade e histórico e consulta seletiva dos fatos nativos já transportados. As regressões de projeto mantêm HBP como descritor, HBM como opções, HBC como dependência e Make como receita do Core. O ensaio de rename usa PRGs diretos. Não transporta vínculo de um produto para outro. A indexação não executa a aplicação. O ensaio de comportamento usa o isolamento de probe.run, com unshare, bwrap, sem rede e ambiente mínimo. Os hashes de artefato, sessões e saídas estão no JSON.

## Interface e validação

[Guia por prompt, CLI e Harbour](USAGE.md) · [Oráculos prévios](ORACLES.md) · [Tarefa reservada](DISCOVERY.md). Protocolo adicional hbci.rename v1 na instalação experimental 0.8.0, ABI 9. Use rename --at arquivo linha coluna --to novoNome. Selecione o início da declaração física, com linha e coluna de bytes em base 1. A identidade inclui namespace, geração e chave local. Os intervalos físicos [start,end) usam bytes em base zero. O diff é visual. O JSON vincula cada intervalo à declaração. O perfil, a receita, a geração e o hash limitam a validade. Os caminhos locais do projeto foram abreviados para $CORE nas evidências.

review requer revisão humana e recompilação. refused explica o primeiro impedimento. diagnostic indica indisponibilidade da visão corrente. Perfil desconhecido e caminho externo seguem o erro de operação da CLI. Uma página insuficiente recusa o conjunto, inclusive acima de 100. Os controles adulteram página, caminho, receita, perfil, coluna e sobreposição. A comparação com a consulta atual precede a escrita. O teste CRLF mantém comentário e literal e confere colunas 35 e 44 após “ação”. Em cada caso o ID completo mudou da geração 3 para 4. O sufixo numérico permaneceu igual nesta amostra. A comparação usa a correspondência física documentada em DECISIONS.md.

## Custo

Milissegundos. Uma amostra por mudança, concorrente com regressões. Frio, quente e atualização medem o indexador. Até revisão inclui reconsulta de integridade, edição, update e primeira resposta instalada. Até validação também inclui consultas de relações, build e execução isolada após a mudança. O controle inicial e a injeção de falha ocorreram antes dessa janela.

| Mudança | Frio / quente | Atualização | Compilação com coleta / decode / persistência | Até revisão / validação | Bytes do fluxo / JSON compacto |
|---|---|---|---|---|---|
| nTotal | 63,89 / 8,26 | 29,08 | 1,26 / 0,59 / 5,46 | 279,11 / 912,96 | 4.111 / 1.613 |
| DoubleIt | 52,50 / 39,06 | 23,39 | 1,28 / 0,96 / 4,95 | 269,43 / 1.006,88 | 6.621 / 1.728 |
| Dormant | 65,72 / 16,86 | 33,12 | 2,33 / 1,21 / 8,71 | 278,81 / 1.085,37 | 6.549 / 1.526 |

Seis amostras por pergunta em novos processos, com composição separada em process_composition_ms. A consulta nTotal levou de 83,10 a 96,43 ms incluindo composição de 0,49 a 0,87 ms. version como aproximação do início do processo variou de 75,46 a 84,45 ms. Não subtrair amostras independentes. O transporte de emissão integra collect_ms, com decode separado. Estado dos perfis 3.267.401 bytes, pico de filho 34.860 KiB. Não estimamos custo do modelo.

A [matriz 8B](results/matrix.json) repete control, off, A, B e C em três rodadas rotativas, dois jobs, cache do SO sem limpeza, com outras suítes concorrentes. workflow_ms inclui aquisição quando pertinente. O custo de zero consultas é o fluxo sem pergunta. As listas repeated e varied somam os primeiros 0, 1, 10 ou 100 processos adicionais e respectivos bytes. Os controles sem consulta só medem build. Para 100 consultas repetidas A levou 15.777, 8.724 e 8.144 ms, B 2.676, 2.309 e 2.287 ms, C 2.070, 3.103 e 2.407 ms. O controle compara as respostas projetadas. Payloads e coberturas diferem e essa carga não mede rename em B ou C. Não há base para migrar ou alegar ganho.

## Regressão e reprodução

[Denominadores e motivos](results/regression.json). A histórica cumulativa passou após a incorporação do mapa. Na instalação final repetimos 41–45 all, runtime, distribuição e adoção, chamadas e Core de 51–55, efeitos de 61–65, 66–70 all, matriz e ensaio local. O histórico inclui resumos com cadeias profundas e ciclos, armazenamento, recuperação, compatibilidade e controle desligado. O reprodutor verifica a versão arquivada de 66–70 e rejeita adulteração. O primeiro teste de alteração do CH esperava recompilação do subconjunto. A geração reaproveitada tinha a mesma receita e produziu o novo destino. O teste agora exige esse reuso e verifica a chamada.

* Dezoito receitas diferenciais, incluindo duas falhas previstas. m19 62/62. RTL com 74 elegíveis entre 112 descobertas, com 38 excluídas. Core 112/112. Na execução separada de chamadas, 33.500,53 ms frio e 450,19 ms quente. Mesmos 2.951 caminhos de extensões inventariáveis fora de experiments em relação à base, sem família do mapa.
* Contrib 74 descritores com 15 aceitos, 58 recusados e um excluído. A relação por caminho preserva os motivos. O universo anterior de 301 permanece separado.
* Cinco grupos PP, quatro de revisão, seis semânticos, link gc0–gc3, três envios, três HRBs e cinco mutações de transporte recusadas. Doze consultas de adoção sem divergências. Os dois exemplos do guia rodaram também a partir dos comandos publicados.

Na raiz do checkout Linux com os pré-requisitos de [SETUP.md](SETUP.md), namespaces de usuário e rede e bwrap disponíveis, execute em Bash.

```bash
set -o pipefail
lab=experiments/upstream-intelligence/71-75-refactor
"$lab/reproduce.sh" all
"$lab/reproduce.sh" historical
"$lab/reproduce.sh" bench | python3 -B "$lab/matrix.py"
git apply --check "$lab"/results/*.diff
```

Os resultados são amostras de processos específicos. IDs, caminhos temporários, sessões, hashes de produto e tempos podem mudar. O pacote experimental não foi lançado nem instalado permanentemente.

## Decisão ao encerrar

A mudança disponibiliza propostas físicas inteiras, com revisão e recusa explicável. Manter A, leitura nativa seletiva e composição externa. Reversão por retorno ao prefixo anterior. O risco principal é interpretar uma prévia local como autorização para editar globalmente. Antes de ampliar, conferir a [dívida](DEBT.md), em especial consumidores externos, origens otimizadas, perfis e efeitos indiretos. O plano reserva a apresentação de ambiguidades, a confiança e os tipos e contratos opcionais de Diego para os lotes posteriores. Nenhuma assinatura inferida. Encerrado em 75.
