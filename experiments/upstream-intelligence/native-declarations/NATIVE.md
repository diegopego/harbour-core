# Caminho da decisão no compilador

A instalação continua exigindo as árvores de construção do Core oficial
4b1fbdf964b8520ccd3a03d710512e50df682f53. Ela aplica
[compiler.patch](../hbci/hbci_runtime/compiler.patch) a um overlay
privado de arquivos selecionados e monta em paralelo a variante de
referência. Tabelas e tokens Bison têm de coincidir nas duas variantes.
O compilador instrumentado só emite eventos quando o coletor abre o
canal normal do observador. A instalação não altera a árvore oficial.

|Ponto|Dado observado|
|---|---|
|`complex.c`, ramo `AS_TYPE`|O lexer oficial já decide se consome AS, qual token retorna e se consome ARRAY OF. A sonda guarda o código decidido e os extremos do trecho consumido. As origens desses tokens vêm das estruturas PP já observadas no HBCI.|
|`harbour.y`, `AsType` e `AsArrayType`|A produção vazia guarda a ausência. Uma produção explícita mantém o token que a selecionou. Isso distingue ANYTYPE e omissão embora ambas possam produzir `' '`.|
|`ParamList`, `VarDef` e `hb_compVariableDim`|A redução encaminha o próprio `HB_VARTYPE` e a localização. O caminho dimensionado mantém o argumento de registro interno `'A'` que o Core já usava e guarda separadamente a cláusula escrita.|
|`hb_compVariableAdd` via observador e `up18_insert`|Só após a inserção nativa observável o evento é emitido, com o ID da própria declaração. A passagem síncrona guarda a evidência antes de perder a escolha da produção e o tipo original.|
|`transport.py`|O evento ABI 11 precisa seguir a declaração cujo ID informa. O consumidor resolve o nome do token pela enumeração gerada pelo mesmo Bison. A tabela de tipos permanece no Core. A coleta relaciona os extremos às revisões lidas pelo PP.|
|`live.py` e `declared_type.py`|A evidência fica na proveniência da geração, junto ao ID indexado e ao selo de coleta. Snapshot, receita, hash do binário, perfil e namespace do índice são os da instalação existente. A consulta só lê a geração atual e revalida entradas pela infraestrutura existente.|

Os caminhos em `-w1` e `-w3` passam pelas mesmas reduções para
parâmetros formais e LOCAL. Essa parte do compilador recebe o tipo
antes de eventual conversão na inserção, como a substituição por
`'O'` quando o catálogo não encontra a classe. Em ambos os perfis,
`hb_compVariableDim` conserva o registro de array. O instrumento usa
o perfil solicitado e não altera o nível de warnings. Os ensaios
observam o tipo escrito, sem conferir validação de tipos em execução.

O protocolo cobra contagem, sequência, checksum, execução e status.
O teste de troca de ID recalcula a soma e ainda recebe recusa. Um
evento ausente com fluxo estruturalmente íntegro fica `unknown`. A
consulta aceita somente a posição ou o ID, junto à seleção de projeto
e perfil. Não há importador de alegações do operador. O checksum
detecta danos no transporte, sem autenticar um produtor que controla
todo o fluxo.

A implementação reutiliza o PP real, os IDs da coleta lexical e sua
validação de origem do inventário 80A–80E. Mantém os consumidores
históricos e os bloqueios de classes, alias, revalidação, fluxo e
efeitos. O mapa fica excluído pelo inventário da instalação. Para
reverter, reative a instalação ABI 10 anterior. A variante de
referência continua disponível no pacote privado.
