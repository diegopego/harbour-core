# Hipóteses e gabarito prévios

Congelados antes da primeira compilação. Colunas começam em 1 e
intervalos de bytes usam fim exclusivo. Os gabaritos identificam
ocorrências físicas independentemente dos IDs da instrumentação.

| Unidade e posição | Seletor escrito | Símbolo esperado | Operação esperada |
| --- | --- | --- | --- |
| minimal.prg 16:6 | nPos | _NPOS | envio 1, atribuição |
| minimal.prg 16:16 | Step | STEP | envio 1, chamada por mensagem |
| minimal.prg 16:24 | nPos | NPOS | envio 0, leitura |
| dispatch.prg 8:13 | Value | VALUE | envio 0, parênteses explícitos |
| dispatch.prg 27:13 | Value | VALUE | envio 0, Self lexical de LeftBox |
| kinds.prg 6:48 | Target | TARGET | envio 0 |
| kinds.prg 2:38 | Target | TARGET | envio 0, literal da tradução |
| tgetlist.prg 163:6, 184:6, 206:9 | nPos | _NPOS | envio 1, atribuição |
| tgetlist.prg 163:16 | Settle | SETTLE | envio 2 |
| tgetlist.prg 184:16, 206:19 | Settle | SETTLE | envio 1 |
| tgetlist.prg 206:29 | nPos | NPOS | envio 0, leitura |
| dbedit.prg 97:12 | skipBlock | _SKIPBLOCK | envio 1, atribuição |

Para a expressão mínima e a real de 206, espero três receptores de
expressão distintos, sintaticamente Self, e ordem de operação
leitura, método, atribuição. Registro da seleção de símbolo pode
preceder a emissão das operações internas. O caractere gerado em
`_NPOS` não tem intervalo físico. Reuso de identidade, inversão da
proveniência física e ausência da mutação nativa refutam a previsão.

Os métodos das fixtures devem gerar instalação emitida no corpo da
função de classe. Pela árvore nativa, os argumentos seletor e
referência pertencem ao mesmo AddMethod. Pelo registro de símbolo,
cada referência deve terminar na própria STATIC gerada. Os três
Value de dispatch devem ter associações distintas. Trocar duas
referências ou retirar o argumento da instalação deve falhar ou
produzir abstenção. A mutação isolada L → X deve manter R e C.
Espero `3`, `LRCC`, `XRCC` e `1112MM` (ignorando apresentação
numérica do terminal no último caso) na VM oficial. A cobertura
de despacho exige o mesmo sítio em Through e o controle via Self.
A CLI jamais deve devolver aresta de destino dinâmico único.

No controle kinds, `Target( 1 )` é invocação direta e `@Target()`
é referência, ambas à STATIC da linha 9. O envio físico Target e
seu homônimo traduzido permanecem mensagens. A conversão nativa
de Eval deve preservar o receptor @Target() e produzir seletor
sintético. A unidade inválida pode produzir eventos, mas a consulta
deve recusar conclusões. Revisão e perfil incompatíveis devem
produzir abstenção.

No caso real, espero vincular AddMethod à STATIC de Settle por
argumentos da mesma expressão, seleção do símbolo e associação
registrada. Espero origem de HBGetList e Settle em 71 e 82 na
referência gerada. A origem da implementação deve ser medida
independentemente. O controle ReadModal deve repetir os três
fragmentos de 08. Em dbedit, o envio e a chamada direta devem ter
identidades independentes. Espero Skipped → 367 e os argumentos
ligados ao parâmetro próprio nRecs e à captura de lAppend no bloco
de 97, como em 12 e 13.

Paridade exige status, presença, tamanho, hash e bytes nos cinco
canais públicos, além dos fluxos pertinentes anteriores. Diferença
pública ou unidade rejeitada bloqueiam conclusões positivas.

## Ajustes na leitura do gabarito

A contagem de bytes da fixture `kinds.prg` coloca os seletores
em 6:49 e 2:39. A tabela inicial errava ambas as colunas por um
byte. O avaliador usa as colunas corrigidas. A linha 184 de
`tgetlist.prg` pertence ao ramo sem C53. O avaliador exige duas
ocorrências na linha 163 somente no perfil original e duas na 184
somente no perfil `sem-c53`. A linha 206 é aferida nos dois.
