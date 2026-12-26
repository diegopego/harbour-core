# Relatório do Upstream 16

Um único índice SQLite importa, valida, conserva e consulta evidências
publicadas dos Upstreams 11 a 15. Ele reabre em outro processo, conserva
as fases e os perfis e troca transacionalmente a ligação consultada.
Para analisar um PRG novo ou editado ainda faltam a captura da invocação
real, um observador unificado no compilador, o manifesto de atualidade
e a ingestão da nova geração. O protótipo ingere fatos medidos.

## Resultados demonstrados

| Frente | Resultado |
| --- | --- |
| 11 · STATIC e acesso | Sete usos de `s_lNoAlert` em três funções, quatro R e três W. No perfil sem `HB_CLP_UNDOC`, a linha medida da declaração está inativa. Em `alert.prg:113`, os dois perfis conservam RW, efeito indeterminado e R em três intervalos. |
| 12 · Captura | Em `dbedit.prg:97`, `nRecs` alcança o parâmetro do bloco e `lAppend` alcança o LOCAL na linha 67. A resolução de `lAppend` tem descritor próprio, slot −1. |
| 13 · Destino local | `Skipped` em 97:36 alcança a STATIC na linha 367, com proprietário lexical `DBEDIT` e bloco na linha 97. O controle distingue chamada de tomada de referência a `Target`. |
| 14 · Mensagem e instalação | A ordem física é `_NPOS, SETTLE, NPOS` e a emitida é `NPOS(0), SETTLE(1), _NPOS(1)`. Cada perfil conserva sua coleta. A instalação emitida leva a `HBGETLIST_SETTLE` e seus três fragmentos de PRG/CH. O destino do envio dinâmico permanece desconhecido. |
| 15 · C e ligação | Quatro usos em Alert compartilham as entradas C 5 e 13 e duas relocações. A seleção aponta às duas definições `HB_FUNC`. `HB_FUN_HB_GTALERT` é o wrapper; a chamada C interna `hb_gtAlert` parte de `gtfunc.c:116` e a ligação registra `gtapi.o`. O mesmo objeto Bridge escolhe `provider-a.o` ou `provider-b.o` conforme a ligação. Sem build, a consulta mostra dois candidatos e se abstém. O controle reservado `local.prg:2` chega à STATIC em 4. |

A bateria também rejeitou revisão errada, coleta incompleta, registro
removido, aresta pendente, mapa ausente e corrupção do cabeçalho do banco.
Validou integridade e chaves estrangeiras, reimportou sem duplicar fatos e
conferiu colisões de identidades locais em perfis, unidades e revisões
sintéticas. A prova de interrupção mata o processo após escrever B na
transação e antes de confirmar. A reabertura conserva A. Uma nova
transação confirma B e preserva a consulta histórica de A.

## Invalidação por camada

| Alteração simulada | Invalidação adicional observada |
| --- | --- |
| Bytes de `alert.prg` | Dois perfis do 11, coleta do 15, `alert.o` e ligação Alert. |
| Bytes do CH compartilhado `inkey.ch` | Sete coletas de Alert, dbedit e tgetlist, `alert.o`, `gtfunc.o` e ligação Alert. |
| Define ou ordem de includes do perfil de Alert | Três coletas Harbour, `alert.o` e ligação Alert. O manifesto continua parcial quanto à resolução de includes. |
| Bytes de `gtfunc.c` | `gtfunc.o` e ligação Alert. |
| Bytes de `hbdefs.h` | Nove objetos com dependência publicada e quatro ligações válidas. As coletas Harbour permanecem consultáveis. |
| Receita de link de A | Ligação A. Os fatos das entradas Harbour/C continuam reutilizáveis no recorte. A ativação da ligação B usa fatos já medidos. |

A fixture `direct.prg` no perfil editado já começa historicamente
divergente daquele arquivo no checkout. Os controles relatam diferenças
adicionais sobre essa linha de base. Para alteração de PRG sem coleta mais
nova, a projeção compatível se abstém e a consulta histórica continua
retornando os fatos anteriores. Busca de include com precedência
desconhecida pode exigir invalidação mais ampla.

## Medições e reprodução

Duas áreas vazias produziram a mesma projeção determinística e mantiveram
checkout, índice Git e 869 arquivos ignorados idênticos. Ambas executaram
a carga em um processo e a leitura em outro. No Linux x86-64 da sessão,
Python 3.12.3 e SQLite 3.45.1, a amostra persistiu **5.503 fatos** em
12 coletas, incluindo um diagnóstico inválido sem fatos positivos.
Os cinco arquivos publicados ocupam **1.233.130 bytes** em disco e
**4.798.727 bytes** descomprimidos. O banco ocupou **9.543.680 bytes**.
A carga medida levou cerca de **318–328 ms**, antes do commit de importação.
A reabertura da conexão levou **0,14–0,16 ms**. A bateria de consultas
levou **20,8–22,9 ms por rodada**, cinco rodadas por área, incluindo a
recuperação de prova bruta pedida pelo gabarito. A troca de build com
commit levou **2,2–2,8 ms**. Os tempos são de relógio monotônico nesta
amostra e não incluem o lançamento do processo na reabertura. A medição
não é uma estimativa para o Core inteiro. [Tempos](results/timing.json)
· [Contagens e projeção](results/projection.json)

```sh
experiments/upstream-intelligence/16-architecture-index/reproduce.sh
```

## Decisão e limites

Adotar um observador opcional no compilador oficial, inicialmente fora
do processo consumidor, com transporte versionado e índice derivado.
Reaproveitar os pontos de observação, o conceito de identidade local,
o gabarito editável e os diagnósticos de abstenção. Substituir executáveis
encadeados e hashes de ambiente escolhidos à mão por captura de
invocação, produtos e dependências efetivas. Manter SQLite como
escolha validada para a prova e reavaliar a persistência com um perfil
de carga real depois da integração.

- As coletas importadas cobrem recortes, constam de versões independentes
  do observador e têm manifestos de atualidade incompletos. O índice
  agrega projeções sem reconciliar IDs do 12/13. Nenhuma consulta afirma
  segurança de renomeação ou ausência global.
- O artefato mede troca de contexto entre duas ligações já coletadas.
  Atualização de fatos de um PRG editado exige outra execução do
  compilador. A camada C conserva as lacunas de bibliotecas preexistentes
  e de headers de sistema no ambiente histórico. O elo do wrapper usado
  na amostra foi medido com GCC, Clang, ELF x86-64 e GNU ld. Outros
  formatos requerem adaptadores próprios.
- Os payloads preservam registros para auditoria e ocupam espaço.
  Ingestão pode abrir as publicações inteiras. Consultas comuns usam o
  índice e apenas a recuperação explícita abre o original. Provas de
  consumo, fluxo de execução e efeitos da VM seguem categorias separadas.
- O próximo passo recomendado é observar uma invocação real de PRG, com
  perfil verificável, transporte unificado e substituição transacional da
  geração após edição. Isso testa a fronteira operacional que os
  instantâneos não demonstram.

[Arquitetura](ARCHITECTURE.md) · [Experimentos](EXPERIMENTS.md)
· [Contrato](CONTRACT.md) · [Consultas reproduzíveis](README.md)
