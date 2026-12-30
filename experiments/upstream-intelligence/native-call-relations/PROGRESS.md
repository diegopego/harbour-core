# N4

Modelo, esforço de raciocínio e velocidade desconhecidos. Sem subagentes.

N4.1 · Base b77765113f, blob N3 8149e9ab26, autorização 43de8ae955.
Em fixtures/main.prg ABI 14 gc0, expression-origin 3:15 seleciona símbolo
38, callees dá local_compiler nas linhas 3 e 8. Índice de 7970 bytes em
66,091 ms. Faltam a ligação ao formal, o RETURN e o receptor.
Exigir b → primeiro p e uso desse p → segundo p, retornos x e soma,
receptores a e x distintos. O uso de a na soma não prova continuidade.
Em pair, os dois filhos da linha 3 invertem as declarações na entrada,
ambos retornam a mesma soma estrutural. Linha 6 tem outro dono.
Exigir posições de emissão e declaração autorizadas pelo Core, sem
propagar valores. Reserva de validação em src/rtl/savebuff.prg 56:7,
exploração em 51:12. Fixar 41 casos de N3, comparar separadamente custos
nos 25 anteriores e preservar recusas. Demais critérios conforme SPEC.

N4.2 · ABI 15 privada. Eventos de construção, retorno, registro formal,
emissão e consumo. Contador independente do número de linhas. A posição
de cada push é medida no laço de hb_compExprUseArgList. Não se interpreta
P-code. Os filhos da soma são lidos depois de hb_compExprSetOperand.

N4.3 · CLI call-relations e call-client.prg, consulta de geração por
posição ou ID de expressão, junções de handles e vínculos inversos.
Teste inicial expôs ausência de tokens de operador e de RETURN em N3
e uma colisão do contador de quadro com o mapa de formais. Corrigidos.
Em cases.prg o Core registra omissão, NIL, referência, bloco e expansão
separadamente. A lista sintática vazia pode conter marcador de omissão.

N4.4 · Na versão preliminar, adoção e paridade revelaram que o hook de
formal via também parâmetros de bloco. O teste N3 isolou outra divergência
de resposta para ID antigo. d4cbe99cfc corrigiu ambas e acrescentou
testemunho do provedor na emissão da tabela. No HBP a consulta passava
a unidade como nome ao catálogo, perdendo candidatos. Fixado o pacote
9c5e849a92e4bfc67f8f7aed21ec5340c7396a28 após a correção. Desafio de
semente 913702461, cliente, atualizações, supressões, mutações e quatro
receitas executados no pacote final. A publicação usa somente os dados
da repetição final. Limite de confiança descrito em PROOF.md.

N4.5 · 41 prévias e 210 edições recompostas, mesmos hashes de candidatas
e diffs. Três passagens sequenciais por ABI nos 25 alvos de N2C. N1,
N2B, N2C, N3, autoridade, distribuição, reversão e adoção repetidos.
O guia de CLI e cliente foi executado com sample.prg. As divergências
históricas estão separadas em REPORT.md. Fim do escopo autorizado.
