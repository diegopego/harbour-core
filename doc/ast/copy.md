# Cópia, clonagem e referências compartilhadas

Experimento 20 do fork. Com hbmk2 da branch no PATH em Linux/GCC,
execute `python3 -B tests/ast/copy/check.py`. A suíte é independente dos
testes normais. Compila em diretórios temporários e usa o Mini-XML incluído
no repositório. Os resultados descrevem esta revisão, inclusive falhas
conhecidas. Não transformá-los em requisitos de compatibilidade.

## Operações observadas

| Chamada | Efeito no destino | Dados aninhados |
|---|---|---|
| ACopy(aOrig, aDest, nInicio, nQtde, nDestino) | Escreve onde houver espaço e devolve aDest | Coleções compartilhadas |
| AClone(aOrig) | Cria um array | Clona arrays e hashes internos, mantém objetos compartilhados |
| hb_HCopy(hOrig, hDest, nInicio, nQtde) | Copia pares para hDest e preserva chaves ausentes na origem | Coleções compartilhadas |
| hb_HClone(hOrig) | Cria um hash e preserva opções | Clona arrays e hashes nos valores comuns. Testamos compartilhamento de objetos e do valor padrão mutável |
| hb_HMerge(hDest, hOrig, acao) | Altera o primeiro argumento. A ação opcional pode executar um bloco | No caso padrão testado o array interno continuou compartilhado |
| hb_HValues(h) | Cria um array dos valores | Não isola os dados aninhados |

Em [arrays.c](../../src/vm/arrays.c), hb_arrayCopy percorre em ordem
crescente. ACopy(a,a,1,3,2) com {1,2,3,4} resultou em {1,1,1,1}. O
refatorador não pode tratar a operação como se lesse uma fotografia da
origem. Em [hashfunc.c](../../src/vm/hashfunc.c) hb_HMerge com bloco
entrega chave, valor e posição. O bloco do teste alterou um elemento do
array da origem e rejeitou a entrada. O destino ficou vazio.

## O alcance de uma clonagem

- [hashes.c](../../src/vm/hashes.c) usa hb_nestedCloneDo para valores
  normais e hb_itemNew para pDefault em hb_hashCloneBody. Após mudar o
  array padrão do clone de 10 para 11, até a próxima chave criada no
  original recebeu 11. Redefinir o padrão do clone via hb_HDefault com o
  padrão original separou os arrays simples neste teste.
- [classes.c](../../src/vm/classes.c) usa hb_itemCopy em hb_objCloneBody
  para objetos aninhados. Alterar um ErrorNew dentro do clone de um
  array ou de um hash alterou a descrição do objeto de origem.
  Já __objClone começa com hb_arrayCloneTo no objeto externo.
- [collections.prg](../../tests/ast/collections.prg) também cobre
  referências internas repetidas, ciclos e blocos que capturam estado.

## Bibliotecas XML

Em [hbmxml/core.c](../../contrib/hbmxml/core.c), mxmlSetUserData usa
hb_itemClone, enquanto mxmlGetUserData usa hb_itemCopy. Armazenamos um
hash com um array contendo 1. Após alterar a entrada para 2, a leitura
do nó devolveu 1. Alterar o resultado dessa leitura para 3 fez a próxima
leitura devolver 3. A entrada foi isolada para esses dados, a saída não.

Na camada de compatibilidade [txml.prg](../../contrib/xhb/txml.prg), os
atributos de TXMLNode são hashes. [hbxml.c](../../contrib/xhb/hbxml.c)
usa hb_arrayClone para os atributos e o clone testado recebeu NIL.
CloneTree substitui oChild a cada iteração. Dos irmãos first e last
restou apenas last. __objClone no primeiro filho manteve os vínculos
com os objetos pai e irmão. Alterar o atributo do pai atingiu a árvore
original. Esse terceiro caso mostra por que clonar um nó, uma subárvore
e todas as referências alcançáveis são operações diferentes.

Em [hbexpat/tests/tohash.prg](../../contrib/hbexpat/tests/tohash.prg),
ACopy preenche o mapa de caracteres fornecido pelo chamador. Outros casos
úteis estão em [hbct/kxlat.prg](../../contrib/hbct/kxlat.prg), que limpa e
preenche a tabela com hb_HCopy e devolve hb_HClone, e em
[hbhttpd/core.prg](../../contrib/hbhttpd/core.prg), que clona o contexto
do template e em seguida insere valores vindos do item em processamento.

## Decisão proposta para COPY e IN

Registrar separadamente qual argumento recebe escrita, quais caminhos
podem continuar ligados à origem e se há execução de callback. Registrar
também de onde o retorno obtém suas referências. Uma função que recebe IN
pode expor dados por meio do retorno, mesmo sem escrever durante a chamada.
Uma cópia rasa de IN pode ter o nível externo editável, enquanto seus
filhos compartilhados continuam sob restrição de leitura.

Para COPY isolado, começar com grafos de dados validados. Preservar aliases
internos, isolar padrões mutáveis e rejeitar recursos sem política definida
de clonagem, como blocos com capturas e objetos arbitrários. Não substituir
automaticamente chamadas existentes de ACopy ou hb_HCopy. Nenhuma alteração
de semântica na VM ou nas bibliotecas foi aplicada neste experimento.
