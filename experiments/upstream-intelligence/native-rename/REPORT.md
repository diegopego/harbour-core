# HBCI · Segunda entrega nativa · Resultado parcial

**A prévia instalada de renomeação ficou bloqueada.** A recompilação
com montagem temporária foi exercitada no laboratório. A ABI 11
instalada preserva a recusa `authority.rebinding`. Não foi liberado
diff para revisão. O mínimo de parâmetro formal e LOCAL com
homônimos e revalidação completa dos vínculos segue pendente.

Base `6826173eb5f37b1d2b488783c6fcce369ea38b12`, referência oficial
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Os blobs de SPIKE-MAIN.md
e SPEC.md no primeiro commit são ambos
`da0e4a754fadfb2a518cdab5aaa804ee8196f07e`. Configuração declarada pelo
operador, GPT-6.3 Astra, Medium, Standard, sem subagentes.

| Etapa | Estado | Evidência |
| --- | --- | --- |
| N2.1 | Reproduzida | Instalações limpas ABI 10 e 11, semente 894702. Oito declarações em -w1 e oito em -w3. Tipos explícitos e ausentes, mudança de tipo, dono, posição, CH, receita, perfil, identidade obsoleta e origem compartilhada. Recusa legada nos dois níveis. |
| N2.2 | Parcial | Dois perfis devolveram 1 uso direto, 0 após redução de `IIf`, 0 para ausência e 0 para o enumerador. No último caso há token físico emitido sem expressão rastreada. Um overlay pontual recuperou o vínculo do enumerador nos dois perfis. A cobertura integral segue sem certificação. |
| N2.3 | Parcial | Em fixture, recompilação neutra igual em produtos e diagnósticos. Edição incompleta sobre montagem privada compilou com status zero e mudou o C, com W0001. Em outro candidato dois usos trocaram de declaração com a mesma contagem e nos mesmos intervalos. |
| N2.4 | Parcial | Geração de identificador inédito, contraexemplos de ausência e vínculo trocado, ativação de define com 0 → 2 expansões, integridade de PRG, estado e produtos e leitura de Alert e ADir. Supressão e adulteração foram exercitadas no protocolo de declaração legado. Os controles específicos de um produto de prévia, incluindo suprimir a recompilação, seguem pendentes. |
| N2.5 | Bloqueada para entrega operacional | Instalação limpa, atualização ABI 10 → 11 e reativação ABI 10 reutilizada. Cliente Harbour e pacote padrão seguem na primeira entrega. Pergunta reservada disponível. Revisão por pessoa ou sessão independente pendente. |

## Declarações, ausência e compatibilidade

A compilação de referência oficial, observada desligada e observada
ligada concordou nos três cenários do controle da primeira entrega
(`-w1`, `-w3` e fonte inválida), total de nove compilações. A supressão
do evento nativo devolveu `unknown` em índice limpo, distinta de
`absent`. A retirada de um evento preservando o selo também resultou
em `unknown`. A adulteração de ID e ABI com checksum recalculado foi
recusada. Reproduzidos cliente Harbour, HBP, Core sem execução e
isolamento das matrizes históricas no ensaio de aceitação.
O adaptador ABI 11 confirmou paridade e projeção léxica em 18/18
receitas históricas, incluindo os dois casos inválidos esperados.

Em `regression.py`, ABI 10 e 11 atingiram a mesma asserção da
expectativa de `classes` para `src/rtl/tgetlist.prg`
(`test_operational.py`, linha 193). Em `runtime_link.py`, ABI 10 e 11
atingiram `StopIteration` na linha 139, na busca de uma linha com
paginação de candidatos de classe. São 2/2 falhas de expectativa
herdada reobservadas em ambas as ABIs. As partes posteriores dessas
suítes continuam sem resultado. Antes da primeira divergência, o
índice confirmado em cada ABI continha 62/62 unidades M19, 112/112
Core e 74/74 RTL. Os testes preservam as asserções. A verificação
da autoridade instalada em ABI 11 recusou seis adulterações ou
entradas fora do recorte e confirmou a ausência dos módulos retirados.

## Recompilação e alcance

O caso de troca de alvos manteve dois papéis de leitura nos offsets
362 e 375. Em uma amostra os destinos foram 327 e 339 no baseline e
339 e 327 no candidato. As posições são em bytes. A prova desse
contraexemplo usa as arestas emitidas pelo compilador. A perda de
cobertura começa antes dessa comparação, na prova de que o conjunto
de arestas disponível cobre toda ocorrência relevante.

Na amostra de quatro compilações com montagem, os tempos observados
foram 3,667 ms no baseline, 3,383 ms na neutra, 3,664 ms no candidato
incompleto e 3,743 ms na troca de alvos. São medições do laboratório,
sem medição de custo de uma prévia instalada. O diretório do projeto
e o estado indexado foram comparados por hash antes e depois das
quatro compilações. Nenhum produto foi escrito no projeto.

Alert e ADir foram indexados em perfil direto, 2/2 aceitos, com 82 e
65 linhas de referências totais do índice e seis e duas dependências,
respectivamente. Ambas as fontes conservaram o hash. Essas contagens
registram alcance da consulta existente por perfil.

## Reprodução e fechamento

Consulte os [comandos](USAGE.md), os [critérios prévios](ACCEPTANCE.md),
a [decisão de autoridade](DECISIONS.md) e a [pergunta reservada](RESERVED.md).
O reprodutor guarda saídas e artefatos em um diretório privado impresso
no início. Para continuar a investigação em outra autorização, o
primeiro elo é uma cobertura independente que ligue ocorrências
aceitas pelo frontend aos eventos de vínculo, incluindo perdas antes
da emissão e fronteiras do PP. Toda ampliação deve passar novamente
pela remoção de mecanismos e pelas mutações de evidência. O encerramento
em N2.5 mantém 91–95 suspensas.
