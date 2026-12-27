# Perguntas e controles antes da execução

Linux x86-64 GNU, hbmk2 gc0, GT CGI, MT para estado. A direto gc0. Os números são observações esperadas por sessão. Nenhum deles autoriza generalização a outros perfis.

* 61. Quanto muda X ao passar por Relay e Change? De 4 por valor continua 4. Duas referências, mesmo X, sem ramo dão 5, com ramo dão 16. Antes da otimização há dois pares de referências a X e um par de encaminhamentos. Controle real em tests/passref.prg.
* 62. Quais conteúdos ficam visíveis? Duas chamadas de fábrica, alias aninhado, clone e índice calculado dão 9,1,1. Trocar o parâmetro por valor não troca a célula original. Hash e objeto dão 8 e 7. Índice e receptor sem prova ficam abertos. No PIE de 60C exigir dois slots e rejeitar recibo trocado.
* 63. O que sobrevive ao retorno? PRIVATE sem parâmetros oculta PUBLIC 3 com 6, chamada interna lê 6 e saída restaura 3. STATIC 1,2. THREAD STATIC 1,1,2 entre dois threads. Campo 11 e MEMVAR 12, ambíguo lê campo. Área 1 muda para 2 via bloco e volta a 1. Mesmo segundo e CH indireto devem equivaler a coleta limpa. Sem folha o build falha.
* 64. Que ambiente escapa? Dois contadores de mesma origem e duas referências ao primeiro devem dar 1,2,1,3. Bloco estendido aninhado conserva a captura. Exigir controles históricos 40,45,50 e erro NVALUE. Sem ligação de sessão à ocorrência não selecionar corpo.
* 65. Quais escritas alcançam o chamador? Change escreve A sempre no prefixo, B apenas no ramo. Por valor não reescreve X. Sem link a cadeia tem candidatos. Folha alternativa muda estado externo com o chamador intacto. Retornos alternativos e recursão devem manter fronteiras. Conferir paginação e histórico, impedir resposta corrente obsoleta.

Controle adicional de resultado do PIE. Mantendo Main e MyFunc, a folha p + 2 deve produzir 23 sem nova escrita STATIC. A versão com STATIC seen recebendo p e retorno seen + 3 deve produzir 24. A substituta p + 4 deve produzir 25. Cada execução exige o hash do produto dos dois slots.
