# Evidências da reprodução

- [Observações por unidade e perfil](observations.json) registra PPT, dependências,
  sequência de alvos expandidos e emitidos, saídas, edições e efeitos. O segundo
  elemento de cada par em `pp_calls` é a sequência no TSV correspondente.
  Os hashes SHA-256 cobrem os arquivos completos dos dois pares comparados.
- [Coordenadas físicas](coordinates.json) materializa o
  [gabarito](../fixtures/intervals.json) com deslocamentos absolutos em bytes e
  colunas por byte e por caractere, de base zero com fim exclusivo. Linhas
  começam em 1. Uma tabulação vale um caractere. Não são colunas de tela.
- [Tokens](tokens/) contém os registros das 17 unidades/perfis de referência
  e do lexer de buffer. Cada linha `token` traz sequência, tipo mascarado,
  tipo com flags, tamanho do valor em bytes, espaços, índice de marcador,
  linha e arquivo do leitor, e valor. Arquivo e valor usam hexadecimal,
  com `-` para vazio. Os registros `include` trazem o caminho em hexadecimal.
  Na cópia publicável, `<include>` representa o diretório de headers do
  export. A comparação original usa os bytes brutos.
- [Verificação](verification.json) registra o resultado de `hbtest` e a
  quantidade de blobs verificados depois dos testes.
