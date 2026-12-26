# Auditoria e critérios de aceitação

As observações abaixo são históricas. A coluna de refutação explicita o que
contradiria a hipótese de reaproveitamento, independentemente do mecanismo
do 16. Os gabaritos da prova foram extraídos dos relatórios, das fixtures
versionadas e dos fatos publicados. As consultas do 16 não recebem esses
gabaritos. [Testes](test_index.py)

| Série | Observação e implementação auditada | Hipótese e critério de refutação |
| --- | --- | --- |
| [01](../01-tools/REPORT.md) | `results/native.txt` e `clang-facts.json` separam expansão, receita C, inicializador, vínculo e execução. ST/MT deram 143/145 referências a `hb_itemCopy`. O exemplo de SEEK depende da tabela RDD ativa. | A receita e a fase da evidência importam. Trocar a receita sem alterar a resposta de perfil ou fundir os destinos RDD em um único alvo refuta a representação. |
| [02](../02-pp-origin/REPORT.md) | `probe.c`, TSVs de `pair` e `pair-swapped`. PPO, PPT e comportamento pré-edição coincidem, mas a mutação física distingue as duas origens. | A interface pública sozinha é insuficiente para origem por token. Um identificador no PPO não deve ganhar intervalo por correspondência textual. |
| [03](../03-pp-trace/REPORT.md) | `copy.patch`, `trace.inc`, `physical.patch`. Marcador e clone seguem até `hb_pp_tokenGet`. CRLF e UTF-8 preservam bytes no recorte. | A identidade lateral sustenta o elo. Trocar argumentos idênticos deve trocar origens. Linha normalizada sem mapa deve ficar parcial. |
| [04](../04-pp-literals/REPORT.md) | `literal.patch`, `memory_probe.c`, `results/observations.json`. Literal de regra e argumento têm origens distintas. `profile.ch` alimenta duas unidades em dois perfis. | Consulta inversa agrega ocorrências sem perder contexto. Alterar só um literal deve afetar somente as ocorrências e os perfis previstos. |
| [05](../05-pp-coverage/REPORT.md) | `collect.py`, `results/initial.json`. A cobertura falsamente vazia do 04 perdeu `QOut` físico. Enumerar o tipo nativo recuperou as sequências 17 e 30. | Cobertura exige denominador e recorte. Zero ocorrências com fluxo observado contraditório refuta a resposta. |
| [06](../06-compiler-pp/REPORT.md) | `observe.patch`, `measure.py` e dados de `tgetlist`. O PP autônomo falhou em `__pragma(WARNINGLEVEL)`. O compilador com callbacks aceitou o PRG nos três perfis. | O observador deve seguir a invocação oficial. Erro, diagnóstico ou saída alterados pelo observador refutam paridade nesse perfil. |
| [07](../07-declarations/REPORT.md) | `parser.patch`, `registry.patch` registram ação e aceitação separadas. `__NONOALERT` aparece apenas com a configuração compatível. | Tentativa e declaração registrada são estados distintos. Um candidato rejeitado no registro não pode ser anunciado como declaração aceita. |
| [08](../08-composite-origins/REPORT.md) | `join.inc`, `provenance.py` e `results/tgetlist.tsv` conservam as duas junções de ReadModal e seus três fragmentos. | Um intervalo contíguo artificial ou a deduplicação da raiz repetida refuta a origem composta. |
| [09](../09-local-bindings/REPORT.md) | `bindings.inc`, `hbexprb.c.patch`, homônimos `cMessage` e `cColorHigh`. Há fusões de expressão e acessos indeterminados. | Slot ou grafia não bastam. Uma troca de declaração ou de papel R/W entre homônimos refuta o índice. |
| [10](../10-codex-queries/REPORT.md) | `hbq.py` e `test_hbq.py` verificam revisionamento, modo histórico e abstenções em instantâneos. | Consulta por fora do recorte deve explicitar o limite. Mudança de CH com PRG intacto ainda afeta a projeção. A avaliação histórica de ferramentas não é repetida no 16. |
| [11](../11-static-bindings/REPORT.md) | `collect11.py`, `observer.inc` e casos Alert/oper. A seleção em STATIC é distinta do recibo de referência consumido. | Sete usos de `s_lNoAlert`, três funções, quatro R e três W. A linha 113 deve manter RW, ? e R em dois perfis. O perfil sem define deve demonstrar inatividade no sítio medido. |
| [12](../12-codeblock-captures/REPORT.md) | `captures.inc`, `collect12.py`, `native.resolve` e `native.capture`. O slot −1 é do descritor. O alvo continua sendo o LOCAL 20. | `97:45` alcança o parâmetro do bloco e `97:52` o LOCAL em 67. O descritor deve apontar para o LOCAL sem substituir sua identidade. |
| [13](../13-function-references/REPORT.md) | `calls.inc`, `evidence.py` e eventos `select/association/final`. A associação ao símbolo de Skipped é posterior à emissão. | `97:36 → 367:17`, proprietário `DBEDIT`, bloco aberto na linha 97. A chamada e a referência no controle compartilham declaração e têm operações distintas. Os IDs do 12 não entram nessa junção. |
| [14](../14-class-messages/REPORT.md) | `messages.inc`, `relations.py` e casos compactados. Instalação emitida liga a referência ao método sem resolver o envio da VM. | `_NPOS/SETTLE/NPOS` é a ordem física e `NPOS/SETTLE/_NPOS` a emitida. A instalação de Settle leva a três fragmentos ordenados de sua implementação em ambos os perfis. Destino dinâmico permanece desconhecido. |
| [15](../15-harbour-c/REPORT.md) | `native.py`, `collect15.py` e `cases/definitions/links` compactados. Quatro usos compartilham duas entradas com relocações. Dois links do objeto Bridge selecionam provedores diferentes. | Sem build, abster da seleção. Com A/B, escolher os membros medidos. `HB_FUN_HB_GTALERT` e `hb_gtAlert` pertencem a elos diferentes. O controle reservado `local.prg` liga 2→4 e não pode herdar fornecedor externo homônimo. |

## Refutação do armazenamento e da atualização

- Em áreas vazias, executar a carga, fechar o processo e consultar em outro.
  Diferença na projeção entre as duas rodadas refuta a reprodução. Uma
  consulta que dependa de carregar as publicações novamente refuta a fronteira.
- Reimportar a mesma publicação deve deixar as contagens idênticas.
  Colisões de sequência, slot ou ID entre perfis, unidades e execuções
  sintéticas não podem cruzar vínculos. O teste usa a mesma identidade local
  nas quatro coletas e provoca uma aresta entre duas delas.
- Um manifesto errado, um registro removido sem atualizar o selo, uma
  declaração pendente mesmo após recalcular o selo e um cabeçalho SQLite
  corrompido devem ser detectados. Um hash de publicação serve para integridade
  acidental e localização de bytes. A autenticidade é a revisão Git verificada.
- Alterar PRG, CH, define, ordem de include, C, header e receita de link
  individualmente deve invalidar conjuntos diferentes. A troca A→B mantém a
  ocorrência Harbour e troca a seleção comprovada. Um processo morto antes de
  confirmar a transação deve deixar A como seleção publicada. Os fatos de A
  continuam consultáveis depois de confirmar B.
- PRG editado sem nova coleta deve continuar consultável no recorte histórico.
  Consultar a projeção atual deve resultar em abstenção. Coincidência de bytes
  observados dá compatibilidade parcial, com lacunas explícitas de manifesto.
