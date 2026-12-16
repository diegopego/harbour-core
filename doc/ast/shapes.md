# Contratos estáticos de hashes

Experimento 23. O código comercial usa hashes comuns. O analisador Python
consome a AST do parser do Harbour e lê [contracts.json](../../tests/ast/shapes/contracts.json)
separadamente. Não há novas palavras-chave, acessores ou checagens na VM.

Na raiz do checkout Linux/GCC já compilado, com Python 3.9+, cc e Git, execute

```sh
python3 -B tests/ast/shapes/analyze.py tests/ast/shapes/contracts.json
python3 -B tests/ast/shapes/check.py
```

O primeiro comando gera um índice JSON somente para leitura. O segundo
ensaia a mudança em uma cópia temporária e descarta a cópia. O analisador
retorna 1 quando há diagnósticos. Requer o compilador normal em bin/linux/gcc
e os objetos de build usados por tests/ast/build-probe.sh. Cada execução
reconstrói o compilador instrumentado temporário. Isso custa tempo na análise.

## Como interpretar

- Cada contrato lista campos obrigatórios com nome exato, incluindo caixa.
  O protótipo assume hashes comuns com chaves textuais sensíveis a caixa.
  Tipos de literais reconhecidos são NUMERIC, CHARACTER, LOGICAL e NIL.
- modules associa arquivo, rotina e parâmetro a um contrato por nome.
  $return identifica uma fábrica que retorna um hash literal. Os acessos
  usam o nome do contrato como identidade mesmo se dois formatos forem iguais.
- O teste cobre criação, leitura, escrita simples, um alias LOCAL direto e
  uma chave escrita no resultado de #xtranslate. O modo --shapes instrumenta
  a origem de strings no pré-processador. Os intervalos são bytes com fim
  exclusivo, sem as aspas. Identificadores convertidos em strings pelo PP
  continuam separados. Uma origem observada em dois contratos gera
  shared-origin mesmo quando a expressão expandida é válida.
- resolve compara byte a byte cada HRB instrumentado com o HRB convencional
  do mesmo fonte. O teste repete essa comparação após a mudança. Renomear
  uma chave muda a constante no PCode. A igualdade é entre compilações
  do mesmo texto, sem comparação binária entre versões do texto.
- A simulação de renomeação altera seis intervalos de Produto em três arquivos
  e a declaração em memória. Duas referências a Fornecedor e a string avulsa
  permanecem intactas. A execução antes e depois imprime 12 45 12 12 preco 20.

## Limites

A análise assume as assinaturas fornecidas. Não verifica os chamadores,
nem examina Main, rotinas omitidas, outras configurações de pré-processamento,
consumidores externos de JSON, chaves construídas em execução ou mudanças
de política de comparação do hash. O índice não autoriza edição automática
em projetos arbitrários. O código de edição atende apenas à amostra fechada.
Tipos de valores são conferidos em literais de construção e escrita.
O analisador cobre corpos lineares simples. Instruções fora do subconjunto
interrompem a análise da rotina com diagnóstico. Não há prova de imutabilidade.

A motivação e as perguntas em aberto estão em [Identidade semântica](identity.md).
