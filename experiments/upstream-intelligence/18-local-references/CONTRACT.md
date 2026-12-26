# Delta do contrato do índice vivo

O Upstream 18 estende o [contrato do 17](../17-live-unit/CONTRACT.md)
com LOCAL simples de função ou procedimento nomeado. Unidade, perfil,
ticket, geração, revalidação, seleção explícita de histórico e publicação
SQLite atômica seguem o mesmo ciclo. As versões do transporte e do
esquema passam a TSV v2 e SQLite v18. Dados v1/v17 são rejeitados com
diagnóstico. Recompile e publique em uma área nova.

## Origem, vínculo e acesso

A origem identifica arquivo, revisão e intervalo físico. O PP associa
a posição ao objeto token antes das transformações. O parser oficial
carrega a identidade até a declaração ou expressão nativa, e o
observador registra LOCAL ou PARAMETER no ponto em que o compilador cria
o descritor e o insere em `pLocals`. A resolução compara o objeto
retornado por `hb_compVariableFind` com o objeto registrado, o proprietário
e o slot nativos. A grafia confere a integridade da origem e o nome da
expressão. Os vínculos vêm dos objetos selecionados pelo compilador.
Os eventos de encerramento delimitam os IDs de proprietários, declarações
e expressões. A identidade pública `geração:id` é local ao banco e à
geração. Cada banco usa sua própria sequência de tickets.

As coordenadas são linha e coluna em bytes base 1, com intervalos
absolutos semiabertos base 0. A projeção agrupa por identidade e intervalo
em um documento da geração. Conflitos observáveis de origem levam à
abstenção. Cada referência inclui a revisão do documento. Os modos de
acesso são os seguintes.

| Acesso | Prova apresentada |
| --- | --- |
| R | Leitura observada |
| W | Escrita observada |
| RW | Leitura e escrita comprovadas no mesmo intervalo |
| A | Endereço fornecido pelo gerador nativo para referência explícita |
| U | Vínculo provado, papel de acesso indeterminado |

A passagem de endereço por si só só demonstra o fornecimento da
referência. O efeito do chamado fica fora do contrato. Ganchos de
operações compostas protegem contra confundir o endereço intermediário
ou a leitura parcial da emissão com o papel completo. O transporte
registra a operação recebida do gerador e o papel projetado. A consulta
com `--details` inclui as contagens `native_events` e `events`.
A inicialização observada aparece em `declaration.initialization`, no
intervalo declarativo, com acesso W. Seu registro é separado dos usos
posteriores, e o operando à direita conserva sua própria ocorrência
quando o compilador a prova.

## Atualidade e cobertura

`state` indica a situação da geração. `binding` indica se a consulta
provou a declaração. Uma geração atual pode ter vínculo desconhecido.
Quando o vínculo é comprovado, `count` conta os intervalos distintos em
`references`. Zero significa zero usos observados. Em todos os casos
`coverage` é `parcial`. As razões em `coverage_reasons.unit` são da
unidade, e `position` descreve lacunas localizáveis no intervalo consultado.
`identity` descreve papéis U nos usos comprovados daquela identidade.
A origem perdida pelo PP só gera razão de unidade. As contagens em
`--details` descrevem os eventos examinados, e há caminhos que nem
sequer chegam aos ganchos.

O histórico conserva a geração solicitada e sua revisão. Para consultas
atuais, o executável, os arquivos observados e as tentativas negativas
são revalidados. Após mudança, `update` repete a receita do perfil ativo
selecionado. Consultas a uma geração anterior requerem `--history`. A
janela entre revalidação do filesystem e entrega da resposta tem os
mesmos limites descritos no 17.

Ficam fora da garantia a completude das referências, ausência de uso,
renomeação segura, efeitos de execução, resolução de capturas ou parâmetros
de bloco e origens geradas em CH. Alguns operadores locais entram por
caminhos de emissão sem a expressão instrumentada. A receita é a
invocação direta do compilador Harbour, com um PRG, configurações do perfil
e resultados próprios da fase de compilação.
