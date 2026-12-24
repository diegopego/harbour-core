# O hash que a VM vê e o significado que o programa lhe dá

Nota de projeto de Diego e Codex · hipótese em investigação

[Objetivo e ponto de retomada do refatorador](roadmap.md)

> Estamos começando a separar o tipo físico do dado de sua identidade semântica.
>
> E isso pode ser muito mais valioso para nosso objetivo de refatoração do que criar novos tipos de dados na máquina virtual.

O hash continua sendo um hash Harbour convencional. A pergunta que cabe à
ferramenta é qual conceito do programa aquele valor representa naquele uso.
Queremos preservar a representação em memória, a passagem de argumentos e
a integração com bibliotecas. O conhecimento adicional pode existir apenas
durante a compilação e a análise.

## Um exemplo que vale preservar

Um produto e um serviço podem ter exatamente as mesmas chaves e os mesmos
tipos de valor. Mesmo assim, mudar o nome da chave de preço dos produtos
pode ser uma decisão exclusiva do catálogo de produtos.

* A **identidade nominal** diz qual declaração dá significado ao campo.
  É o que importa para escolher os usos atingidos pela renomeação.
* A **compatibilidade estrutural** pergunta se os campos disponíveis bastam
  para uma operação. Uma rotina que lê um preço pode servir aos dois.

Aceitar ambos em uma operação não autoriza editar a chave de ambos.
Se uma única linha da rotina comum lê a chave dos dois, trocar o texto
naquela linha afetaria também o serviço. A mesma questão aparece em uma
regra de pré-processamento compartilhada por vários módulos.

## Critério para continuar

Quanto conhecimento conseguimos propagar a partir de poucas declarações
explícitas, sem repetir em contratos o programa inteiro? Queremos medir
o que se ganha e onde a informação se perde. Um nome de variável, chaves
iguais e um único chamador observado não provam identidade universal.

O [experimento 23](shapes.md) distinguiu campos usando contratos explícitos
nos retornos e parâmetros de uma amostra controlada. A compatibilidade
estrutural geral e a segurança de uma renomeação em todo um sistema seguem
em aberto. Esta nota preserva uma direção de pesquisa, sem compromisso
com sintaxe nova, imutabilidade ou um tipo nativo.

## Experimento 25 · identidade entre módulos

No [contrato da amostra](../../tests/ast/shapes/flow/contracts.json) há duas
declarações de retorno, uma por fábrica. Cada formato contém apenas a chave
numérica `"preco"`. A entrada da análise é Pedido. Não declaramos tipos para
os parâmetros de Calcular nem para a função estática Repassar.

1. Em catalog.prg, CriarProduto e CriarServico introduzem as identidades.
2. Em order.prg, Pedido armazena o primeiro valor em um LOCAL, cria outro
   nome para ele e chama Repassar. O retorno conserva a identidade recebida.
3. Em billing.prg, Calcular recebe X e Y. A leitura de X passa por outra
   variável local e pela expansão de VALOR DE em price.ch.
4. Inverter os argumentos inverte as identidades. Se as duas ordens
   coexistirem, o mesmo intervalo de bytes em price.ch serve a dois contratos.
   O mesmo ocorre com o acesso direto em billing.prg. O índice registra
   shared-origin nos dois pontos. Essa situação exige uma decisão de projeto.

A análise distingue chamadas estáticas locais de funções públicas na amostra.
Reutiliza o resultado de uma função somente para a mesma sequência de
identidades. A origem nominal depende das declarações das fábricas.
Sem elas, a semelhança dos dados não resolve a ambiguidade.

A partir da raiz do checkout Linux/GCC já compilado, execute

```sh
python3 -B tests/ast/shapes/flow.py tests/ast/shapes/flow/contracts.json
python3 -B tests/ast/shapes/check_flow.py
python3 -B tests/ast/shapes/http_inventory.py
```

O primeiro comando produz JSON. O segundo faz modificações em uma cópia
temporária. No cenário com apenas uma ordem, a mudança de preco para
precoVenda em Produto requer duas edições de fonte, no construtor e no .ch,
além da atualização do contrato em memória. A execução com -gc0 e -gc3
preservou a saída `12 45 preco`. A instrumentação e o compilador convencional
geraram HRBs idênticos para cada versão dos três módulos analisados.

### O limite observado no servidor HTTP

O terceiro comando percorre a AST de core.prg, widgets.prg e log.prg em
contrib/hbhttpd, com os includes de hbssl. Conta somente o primeiro índice
de nós VariableAt sobre variável HCONFIG ou mensagem HCONFIG. Nesta revisão,
os 48 acessos encontrados estão em core.prg. São 34 chaves literais em
mensagens, 12 em variáveis e 2 expressões em mensagens. Trace aparece 29
vezes entre as 46 literais. A contagem exclui chamadas como hb_HHasKey.

Em UHttpd:Run, o laço sobre a configuração fornecida pelo chamador usa
xValue:__enumKey para consultar e atualizar a configuração interna. Uma
renomeação precisa levar em conta também as chaves fornecidas pelos clientes.
Esta medição é sintática. Ela não estabelece que todos os receptores com o
mesmo nome designam o mesmo contrato. Nenhum fonte do servidor foi editado.

### Limites do ensaio

A análise parte de uma entrada sem argumentos em um conjunto fechado de
módulos. Trata corpos lineares com locais inicializados, chamadas diretas,
retornos e leituras simples. Não segue escritas, controle de fluxo geral,
recursão, passagem por referência, propriedades de objetos ou estruturas
aninhadas. Um diagnóstico interrompe a exploração do caminho não suportado.
O índice pode estar incompleto. A edição do teste é exclusiva da amostra.
O próximo teste de maior valor é acompanhar as chaves fornecidas pelos
chamadores de Run até a validação e o uso interno da configuração.

## Hipótese que surgiu ao acompanhar as chamadas

Talvez possamos concentrar as declarações explícitas nos pontos em que a
informação semântica nasce ou atravessa uma fronteira importante do sistema.
Entre esses pontos, a ferramenta pode acompanhar o que já foi declarado
enquanto o caminho for inequívoco. Assim, o programador pode escolher nomes
que expressem a intenção do código sem repetir tipos em cada variável local.

O experimento anterior dá uma razão para investigar essa hipótese. Duas
declarações de retorno bastaram para distinguir dois hashes estruturalmente
iguais mesmo depois de atravessarem uma função intermediária. A inversão
dos argumentos também mostrou que a identidade observada depende da chamada.

A pergunta seguinte é se o próprio programa já expressa parte do contrato.
Em UHttpd:Run, o servidor constrói uma configuração padrão e verifica cada
opção recebida. Se conseguirmos ligar essas duas operações na AST, talvez
possamos dispensar uma segunda lista de campos mantida pelo programador.

## Experimento 27 · quando o programa já descreve a interface

O servidor HTTP trouxe uma distinção útil. A inicialização de um hash mostra
os valores que existem naquele instante. A regra que aceita ou rejeita as
opções do chamador nos diz por que aquela lista importa. Juntas, as duas
operações fornecem evidência de um contrato de entrada. Um hash literal
isolado também poderia ser apenas o ponto de partida de uma coleção aberta.

Em [core.prg](../../contrib/hbhttpd/core.prg), UHttpd:Run cria 11 opções
padrão. Para cada opção recebida, o método consulta hb_HHasKey, compara os
ValType, retorna falso em caso de falha e grava o valor sob a mesma chave.
O protótipo confere essa sequência na AST. A grafia e o tipo de cada campo
vêm da inicialização. A chave de entrada é dinâmica, mas o programa já
limita o conjunto de valores que ela pode assumir quando chega à gravação.

Em [eshop.prg](../../contrib/hbhttpd/tests/eshop.prg), o cliente cria o
servidor com UHttpdNew e fornece dez opções em Run. O analisador localizou
as 21 ocorrências físicas de chaves e distinguiu os dois lados da interface.

| Evidência | Consequência para esta revisão |
|---|---|
| O laço percorre somente as opções recebidas | BindAddress pode ser omitida. O servidor mantém 0.0.0.0 |
| A consulta à chave distingue maiúsculas de minúsculas | port é rejeitada mesmo que Port exista |
| O tipo de Trace é bloco | Um lógico é incompatível. A assinatura do bloco permanece desconhecida |
| O tipo de Mount é hash | As rotas internas não viram campos da configuração |
| Port recebe nPort, inicializada com 8002 na chamada anterior a QOut | O valor observado passa pela verificação numérica |
| Um segundo IF rejeita Port abaixo de 1 ou acima de 65535 | 70000 passa pelo tipo e falha pelo intervalo. A condição por si só não exige um inteiro |

Em cópias temporárias, acrescentamos uma opção a ambos os lados sem alterar
o analisador. Ele encontrou a décima segunda opção. Ao baixar o limite
superior para 8001 somente no servidor, o mesmo cliente passou a gerar
out-of-range. Ao inverter a comparação de tipos, o protótipo deixou de
reconhecer a regra. Nenhuma lista externa de campos foi necessária.

### O que fica em aberto

Esta evidência permite sugerir diagnósticos locais e localizar configurações
que merecem revisão. O conjunto de clientes possíveis continua aberto.
Renomear uma chave de configuração pública pode quebrar clientes ausentes
do checkout. Conhecer as chaves permitidas e conhecer todos os seus usos
são problemas diferentes.

O [analisador](../../tests/ast/shapes/http_contract.py) é especializado em
UHttpd:Run e Main do eshop. Reconhece o formato de validação observado,
a chamada imediatamente posterior à criação do servidor e uma atribuição
local específica no último argumento de QOut. Não prova ausência de efeitos
entre as operações. A checagem do intervalo reconhece um padrão de IF.
A validação de SSL, os callbacks, o filtro de firewall, a semântica das rotas
e as demais condições de execução estão fora do ensaio.

### Reprodução

Na raiz do checkout Linux/GCC compilado, use

```sh
python3 -B tests/ast/shapes/http_contract.py
python3 -B tests/ast/shapes/check_http.py
```

O primeiro comando emite JSON com as origens, os tipos e o intervalo.
O segundo compara HRBs com e sem instrumentação para cada fonte analisado
e exercita mudanças em cópias temporárias. Também executa em -gc0 e -gc3
uma classe isolada com os trechos originais de inicialização, validação e
intervalo. Não inicia o servidor nem executa o comércio eletrônico completo.
As portas 0 e 70000 falharam, 1 e 65535 passaram. A próxima pergunta é
quanto desse reconhecimento sobrevive a uma validação equivalente escrita
de outra forma ou dividida entre funções.

## Decisão de projeto após o experimento 27 · adoção voluntária

Neste diário, “projeto antigo” descreve a idade do sistema. Diego usa
“legado” para um programa sem testes. Um projeto antigo pode ter testes e
um programa novo pode ser legado. A escolha de usar o recurso independe
dessas duas características.

O caminho previsto para uma equipe que decide adotar o recurso é ativar
os alertas, ajustar o código e então ativar os erros. A política proposta
para os contratos de hashes segue os três níveis já discutidos.

| Nível | Comportamento previsto |
|---|---|
| 0 · Desativado por padrão | Mantém a compilação convencional. |
| 1 · Alerta | Informa as violações e permite compilar enquanto a equipe faz os ajustes. |
| 2 · Erro | As mesmas violações impedem a compilação. |

A equipe escolhe quando mudar de nível. O nível de alerta deve antecipar
os diagnósticos do nível de erro. Esta seção registra a política de projeto.
O protótipo de hashes ainda não implementa esse flag.

Facilitar a adoção em projetos antigos por meio da dedução automática de
contratos está fora do objetivo. Encerramos por ora a linha de investigação
proposta ao fim do experimento 27. Os resultados ficam como registro.
Continuamos distinguindo a propagação de uma identidade explicitamente
declarada da tentativa de deduzi-la pelas chaves ou validações do programa.
Quais declarações exigir em cada contexto ainda é uma questão aberta.

## Experimento 29 · declarar no fonte e preservar a identidade antes da expansão

Voltamos à propagação de declarações explícitas. A principal descoberta foi
onde a identidade desaparece. Em [complex.c](../../src/compiler/complex.c),
_AS_HASH usa a mesma posição da tabela que _AS_VARIANT. Assim, AS HASH
chega à gramática como AS_VARIANT e AS ARRAY OF HASH como AS_ARRAY.
[harbour.y](../../src/compiler/harbour.y) preserva o nome em AS CLASS
e AS ARRAY OF CLASS, com tratamento específico de objetos. Reutilizar uma
declaração de classe para um hash confundiria essas duas identidades.

Em [hbmain.c](../../src/compiler/hbmain.c), hb_compClassAdd e
hb_compDeclaredParameterAdd dependem do nível de avisos 3.
hb_compDeclaredAdd também pode operar no modo experimental de retornos.
Por isso lemos a declaração na AST antes de depender dessas tabelas.
A configuração do nível de avisos do compilador continua independente da
política do analisador.

### O ensaio

O [cabeçalho opcional](../../tests/ast/shapes/source/syntax.ch) define duas
regras do pré-processador. A declaração de campo é consumida por #xcommand.
A anotação nominal é traduzida para AS HASH convencional por #xtranslate.
A compilação instrumentada acompanha os tokens ativos antes dessa perda,
associa os nomes às reduções do parser e preserva as posições nos arquivos.
O verificador usa a representação interna dos ensaios anteriores em memória.
O programador mantém uma única declaração de cada campo no fonte.

```harbour
DECLARE HASH Produto KEY "preco" AS NUMERIC
DECLARE HASH Fornecedor KEY "preco" AS NUMERIC
```

A [fábrica](../../tests/ast/shapes/source/factory.prg) usa a forma existente
de declaração separada da definição, com a extensão experimental de tipo.

```harbour
DECLARE Produto() AS HASH OF Produto

FUNCTION Produto()
   RETURN { "preco" => 12 }
```

Os parâmetros em [prices.prg](../../tests/ast/shapes/source/prices.prg)
recebem AS HASH OF Produto ou AS HASH OF Fornecedor. LOCAL h := hProduto
conserva o contrato. A identidade vem das declarações, independentemente de
os hashes terem exatamente os mesmos campos. Nenhum JSON de entrada.

### Reprodução

Na raiz de uma build Linux/GCC do fork, com Python 3.9 ou superior, execute

```sh
python3 -B tests/ast/shapes/check_source.py
python3 -B tests/ast/shapes/source_contracts.py tests/ast/shapes/source factory.prg prices.prg --level 2 --preview Produto preco precoVenda
```

O segundo comando retorna um relatório JSON com um diff proposto. Não altera os
arquivos. O nível 0 é desativado por padrão. O nível 1 informa as violações
e retorna sucesso. O nível 2 aponta as mesmas violações e retorna falha.
A prévia só opera no nível 2 sem diagnósticos. Esses níveis pertencem ao
analisador. Compilar com harbour ou hbmk2 sozinho não exige os contratos.

### Resultado e limites

A prévia alterou sete intervalos físicos, incluindo a declaração comum nos
dois módulos, a fábrica, a regra em prices.ch, leituras e escrita. Preservou
as três ocorrências de Fornecedor e a string avulsa. O teste aplicou a
mudança apenas em cópia temporária. Antes e depois, -gc0 e -gc3 imprimiram
12 45 12 12 preco 20. Em cada versão, retiramos as anotações mantendo as
linhas e obtivemos HRBs idênticos byte a byte aos da versão anotada para
cada módulo. Também conferimos a paridade do compilador instrumentado.

Uma constante do pré-processador pode alimentar uma chave e uma string
comum. Mesmo que só um contrato use a chave, alterar a constante mudaria
o texto comum. O teste compara as ocorrências físicas dos literais indexados
com as expansões observadas na AST dos módulos selecionados. Tanto esse
caso quanto uma regra compartilhada entre contratos impedem a prévia.

O exercício cobre fábricas sem parâmetros com retorno literal, parâmetros
anotados e corpos lineares do subconjunto do experimento 23. As chaves da
declaração são strings simples com grafia de identificador ASCII e caixa
significativa. Ainda não verificamos todos os chamadores, rotinas sem
contrato, hashes aninhados, caminhos condicionais ou outras configurações
de inclusão. Esta versão não exige anotações nas rotinas omitidas. A prévia
é material para revisão. O próximo passo é integrar as declarações de fonte
ao acompanhamento de chamadas do experimento 25 e testar o mesmo parâmetro
recebendo contratos nominalmente diferentes.

## Experimento 30 · DECLARE, chaves indiretas e índices de coleção

A sintaxe que o programador vê e a declaração que chega ao compilador podem
ter histórias diferentes. Há quatro casos que precisamos distinguir.

| Fonte | O que ocorre nesta revisão |
|---|---|
| DECLARE Dobro( n AS NUMERIC ) AS NUMERIC | A gramática nativa declara a assinatura de função sem precisar de hbclass.ch |
| DECLARE Caixa Ler() AS NUMERIC | A produção com ClassInfo declara a descrição de uma classe e seu método |
| DECLARE variavel | O analisador léxico interpreta essa forma como PRIVATE |
| DECLARE HASH Produto KEY "preco" AS NUMERIC | A regra experimental de syntax.ch consome a linha. Sem o cabeçalho, o teste direto produziu E0030 |

A [gramática](../../src/compiler/harbour.y) contém as produções Declaration
e ClassInfo. O [analisador léxico](../../src/compiler/complex.c) decide
quando retornar PRIVATE. Em [hbclass.ch](../../include/hbclass.ch),
CREATE CLASS, VAR e METHOD geram, entre outras coisas, _HB_CLASS e
_HB_MEMBER e chamadas para construção da classe. O exemplo DECLARE HBClass
está dentro de #if 0. A comparação dos .ppo mostrou que definir
HB_CLS_NO_DECLARATIONS antes de incluir hbclass.ch remove inclusive
DECLARE Dobro e anotações AS. AddMultiData e AddInline permaneceram.
Na amostra com esse modo o analisador diagnosticou a perda das declarações.
Isso não garante detectar toda combinação de regras de terceiros. Manter
DECLARE HASH provisório até resolver o isolamento da sintaxe.

### Qual parte de uma expressão precisa ser conhecida?

Na [declaração do pedido](../../tests/ast/shapes/paths/order.ch), cliente
é um hash de Cliente e itens é um array de hashes de Item. Cliente e Item
possuem uma chave chamada preco. O fonte explicita o tipo dos elementos.
O índice n escolhe uma posição. O nome do campo a buscar continua explícito.

| Expressão | Política do protótipo |
|---|---|
| h[ "itens" ][ n ][ "preco" ] | A chave final pertence a Item |
| h[ "itens", n, "preco" ] | Mesmo caminho na AST |
| h[ "cliente" ][ "preco" ] | A chave final pertence a Cliente |
| h[ "itens" ][ n ][ cChave ] | Chave dinâmica |
| h[ "itens" ][ n ][ CHAVE ] com #define de string | Chave indireta, mesmo quando o texto é conhecido |
| h[ "itens" ][ Executar() ][ "preco" ] | Expressão de índice fora do subconjunto atual |

Uma constante do pré-processador pode ser determinada na compilação.
A restrição experimental preserva a visibilidade das referências. O teste
marca strings provenientes de #define ou tradução de um único token.
Uma regra de comando que contém a própria chave literal em seu resultado
pode continuar indexada pela origem no .ch. Estes mecanismos não cobrem
todas as formas de produzir texto pelo pré-processador. O nível 1 avisa,
o 2 impede a prévia. São níveis do analisador externo.

O [teste](../../tests/ast/shapes/check_paths.py) liga a declaração de retorno
de NovoPedido à entrada Consulta, em outro .prg. A função estática Repassar
devolve o argumento. Ler recebe Pedido. Uma troca para um contrato nominal
diferente com os mesmos campos produziu argument-contract-mismatch. A
mudança de preco para valor em Item afetou a declaração, duas construções
e uma leitura. As três referências de Cliente foram preservadas. Antes e
depois, a execução com -gc0 e -gc3 produziu Ana 50 45.

Na raiz do checkout Linux/GCC compilado, execute

```sh
python3 -B tests/ast/shapes/check_paths.py
python3 -B tests/ast/shapes/source_contracts.py tests/ast/shapes/paths order.prg route.prg --entry Consulta --level 2 --preview Item preco valor
```

A análise assume o contrato de homogeneidade do array. Não prova que n é
um índice válido nem que código externo preservou os elementos. A busca
cobre os módulos selecionados, a configuração ativa, as rotinas contratadas
e os caminhos diretos suportados a partir da entrada declarada. A operação
produz uma prévia para revisão. A edição do teste ocorre em cópia temporária.

## Decisão após o experimento 30 · autoridade do pré-processador

O programador escolhe os includes, as definições, a ordem das regras e os
flags. A ferramenta respeita o efeito dessas escolhas na configuração
analisada. Não cria uma etapa para proteger declarações, alterar a prioridade
de traduções ou reativar contratos que uma regra eliminou.

A distinção importante é entre significado e localização. Para saber qual
operação ocorre, seguimos a expansão efetiva. Para saber onde editar,
preservamos a origem dos tokens em .prg e .ch. Por exemplo, se uma regra
elimina uma declaração, não a recuperamos como contrato ativo. Se uma regra
produz uma leitura de campo, a busca pode apontar a expressão que a gerou.

Os níveis de rigor avaliam o programa resultante. Se uma política exigir
um contrato e ele estiver ausente, o motivo do diagnóstico é essa ausência.
O simples uso de uma tradução não constitui violação. Uma origem física que
afeta vários símbolos ainda precisa ser identificada na prévia de edição.

O diagnóstico experimental de declarações removidas no ensaio 30 fica
registrado como comportamento do protótipo, sem virar requisito de proteção.
Esta decisão orienta o desenho. Não modifica o analisador neste commit.

## Experimento 32 · o que chegou à análise e onde editar

A decisão anterior agora está no protótipo. A expansão escolhida pelo
pré-processador prevalece. Não há teste especial para hbclass.ch nem para
HB_CLS_NO_DECLARATIONS no analisador. Se a configuração não fornecer
contratos, o verificador de contratos relata no-contracts. Se uma assinatura
ativa mencionar um contrato ausente, relata unresolved-contract.

O problema do experimento anterior era confundir qualquer regra que
apagasse uma linha iniciada por DECLARE HASH com a regra de declaração.
Agora as regras opcionais de [syntax.ch](../../tests/ast/shapes/source/syntax.ch)
usam a convenção de um marcador de resultado nulo inicial, <-name->.
Esse recurso já existe no Harbour e não emite código. A instrumentação
observa esse marcador nas regras de contrato que venceram a expansão.
Uma anotação de tipo intermediária que desaparece antes do parser não
cria por conta própria uma assinatura. O marcador é uma convenção deste
protótipo, sem garantia de exclusividade diante de regras de terceiros.

A [suíte](../../tests/ast/shapes/check_active.py) usa fontes em cópia
temporária. Uma regra vazia ativada por SEM_PRODUTO apaga um contrato.
Outra, ativada por SEM_RETORNO, retira apenas uma assinatura de retorno.
A função que perdeu a assinatura sai do conjunto analisado por contrato.
A declaração de retorno da outra função permanece. Um terceiro teste muda
a chave de uma tradução conforme o ramo ativo do .ch.

### Busca de referências

Na raiz do checkout Linux/GCC compilado, execute

```sh
python3 -B tests/ast/shapes/check_active.py
python3 -B tests/ast/shapes/source_contracts.py tests/ast/shapes/source factory.prg prices.prg --level 1 --references Produto preco
python3 -B tests/ast/shapes/source_contracts.py tests/ast/shapes/paths order.prg route.prg --entry Consulta --level 2 --references Item preco
```

A opção -D NOME pode ser repetida para escolher as definições da compilação.
A busca preserva os diagnósticos do conjunto selecionado e filtra as
ocorrências pelo contrato e pela grafia exata da chave. source indica a
origem física da chave. receiver, quando disponível, localiza a variável
receptora do acesso. Linhas e colunas em bytes começam em 1. Os intervalos
start e end continuam em bytes, a partir de zero e com fim exclusivo.

No teste com duas ocorrências de PRECO DE, a busca contou oito ocorrências
incluindo a declaração, mas apenas sete intervalos físicos distintos.
Dois receptores no .prg, em linhas diferentes, apontaram para a mesma
chave em prices.ch. A prévia editou essa chave uma única vez.

A busca cobre a configuração ativa e o subconjunto de rotinas suportado.
Ela não prova a inexistência de outros consumidores. Uma regra de terceiro
que substitua a nossa pode mudar esse conjunto. Essa escolha é do projeto.

## Experimento 33 · um nome, dois destinos, uma única linha no .ch

A resolução de chamadas agora usa a mesma tabela em
[project_symbols.py](../../tests/ast/project_symbols.py) e na propagação dos
contratos entre funções. Primeiro reunimos as definições dos módulos
selecionados. Para chamadas diretas procuramos uma rotina estática no módulo
chamador e, em seguida, uma pública. Assim é possível indexar chamadas
recursivas e mutuamente recursivas sem executar nem desenrolar a recursão.

O teste mais revelador está em [calls.ch](../../tests/ast/symbols/calls.ch).
Com LOCAL_CALL, a regra PRECO DE chama Preco. A expansão em main.prg
resolve para a função pública de public.prg. A mesma expansão em store.prg
resolve para a estática local. Com entrada 3, os resultados são 103 e 13.
Na busca, cada referência pertence à sua definição. Na prévia, alterar
o token Preco compartilhado mudaria os dois destinos. A ferramenta informa
a colisão e não oferece essa edição. Sem LOCAL_CALL a regra chama Geral,
e as duas funções Preco podem ser renomeadas separadamente nessa configuração.

Outra nuance veio de DO Exibir WITH n. O analisador léxico consome dois tokens
para gerar DOIDENT. O teste de origem agora registra o nome da rotina após
consumir DO. O ensaio usa -m e a lista explícita de módulos. Ele não acompanha
a procura implícita de arquivos feita por outras configurações de DO.

### Como reproduzir

Na raiz do checkout Linux/GCC compilado, com Python 3.9 ou superior, execute

```sh
python3 -B tests/ast/check_symbols.py
python3 -B tests/ast/project_symbols.py tests/ast/symbols main.prg store.prg public.prg class.prg --profile - --profile LOCAL_CALL --find store.prg Preco
python3 -B tests/ast/project_symbols.py tests/ast/symbols main.prg store.prg public.prg class.prg --find public.prg Dobrar --preview DuplicarValor
python3 -B tests/ast/project_symbols.py tests/ast/symbols main.prg store.prg public.prg class.prg --find main.prg n --owner Main
python3 -B tests/ast/project_symbols.py contrib/hbhttpd core.prg widgets.prg log.prg -I contrib/hbssl --find core.prg ProcessConnection --preview ProcessClient
```

Cada --profile seleciona uma compilação, com definições separadas por
vírgulas. O hífen representa a configuração sem definições adicionais.
O módulo de --find é o da definição. A resposta inclui os locais físicos,
os papéis, os perfis e as origens compartilhadas. Para locais e parâmetros,
--owner seleciona a rotina. Os vínculos de captura vêm dos eventos do
compilador. Só há prévia para rotinas.

### Verificação e limites

A prévia recompila cópias temporárias dos módulos nas configurações pedidas.
A comparação de [HRB v2](../../tests/ast/hrb_check.py) permite trocar apenas
o nome da rotina nas entradas de função e símbolos pertinentes. Compara
também o corpo de cada função, os atributos dos símbolos e a ordem das
tabelas. Essa verificação conservadora pode excluir mudanças válidas.
O teste ainda recompila os exemplos com -gc0 e -gc3 e os executa.

A rotina Dobrar tem seis origens físicas, incluindo DECLARE, endereço
@Dobrar(), chamada em bloco e tradução em .ch. O método homônimo de Caixa
e a string avulsa permaneceram intactos. Em hbhttpd a busca por
ProcessConnection localizou duas referências passadas a hb_threadStart
e uma definição. A prévia preservou o PCode dos três módulos. Não executamos
o servidor.

O índice é parcial. Ele não resolve despachos por strings, métodos virtuais,
todos os símbolos externos ou perfis fora da seleção. A referência a um
endereço de função não identifica todas as suas invocações posteriores.
A verificação binária não garante a compatibilidade de consumidores externos
ou de nomes observados em execução. Nenhum arquivo pesquisado é reescrito.

## 34. Uma renomeação pode compilar e trocar o método executado

Em tests/ast/messages, Esquerda define Valor() com resultado 10 e ViaSelf()
chama ::Valor(). Especial herda ViaSelf() e redefine Valor() com resultado 30.
Em uma cópia temporária alteramos apenas o nome da implementação em Especial
para ValorNovo. O programa compilou com -w3 -es2 e terminou normalmente nos
modos -gc0 e -gc3. Sete dos dezoito resultados mudaram de 30 para 10.
A implementação herdada continuava disponível com o nome antigo. A mudança
atingiu inclusive ViaSelf(), WITH OBJECT, o parâmetro declarado e b:&msg().

Em Dupla, FROM Esquerda, Direita produziu 10. Em Inversa, inverter as bases
produziu 20. Na primeira, ::Super:Valor() produziu 10 e ::Direita:Valor()
produziu 20. São observações dessas classes. A busca mantém os dois candidatos
quando há bases concorrentes. Um local AS CLASS Esquerda recebeu uma instância
de Especial e respondeu 30. A classe declarada ajuda a delimitar a busca,
mas não determina a implementação chamada.

A mesma ocorrência de Valor em read.ch gerou três envios. Uma edição física
atingiria todos. Em Outra, a leitura de Valor e a atribuição correspondem
a VALOR e _VALOR. A concatenação do prefixo do ASSIGN perdeu a origem do
seletor. Com classex.ch de contrib/xhb, PROPERTY Valor gerou FVALOR e
_FVALOR sem posição direta. Não inventamos intervalos para editar.

O índice experimental lê registros AddMethod, AddInline e AddMultiData do
padrão oClass de hbclass.ch. Em core, widgets, log e tests/eshop de hbhttpd,
encontrou 14 classes e 98 mensagens, incluindo os seletores de escrita.
Identificou UHttpd:Run e deixou oServer:Run() sem destino porque o receptor
não tinha declaração explícita. O servidor não foi executado.

A saída é sempre parcial. Os candidatos usam apenas a hierarquia encontrada
nos módulos selecionados. Uma lista vazia indica falta de resolução. Uma lista
unitária também não prova o destino. A análise não modela a tabela completa
da VM, escopos de blocos com sombreamento, atribuições compostas, registros
arbitrários ou mudanças de classe em execução. Envios com seletor calculado
aparecem separados em dynamic, sem associação a um nome específico.
A busca é somente para consulta. Antes de editar uma família de métodos,
precisamos verificar a preservação dos despachos e das origens compartilhadas.

```sh
python3 -B tests/ast/check_messages.py
python3 -B tests/ast/messages.py tests/ast/messages main.prg models.prg extension.prg -I contrib/xhb --find Valor
```

## 35. Uma ocorrência física pode participar de várias execuções do PP

Em tests/ast/ppflow/use.ch há uma só palavra, MOSTRAR. Incluímos esse
arquivo duas vezes no mesmo módulo, primeiro via switch.ch, depois diretamente.
Na primeira inclusão a chamada final foi Dois() ou Tres(), conforme -dOUTRO.
Na segunda foi Um(). Até as posições físicas da regra e do uso de DESTINO
eram iguais nas duas expansões. O argumento que definiu o destino veio de
switch.ch na primeira e de main.prg na segunda. O efeito da troca continuou
depois de sair de switch.ch. Outra tradução de LER() prevaleceu até que
#xuntranslate removesse a regra mais recente. Depois() ainda enxerga a regra
anterior, mesmo sendo outra função.

### Onde está o estado

- doc/pp.txt, especialmente os itens 15 a 17 e 21 a 25, descreve Clipper e
  propostas históricas. doc/pragma.txt documenta, entre outros recursos,
  RECURSELEVEL. A referência para o comportamento atual é src/pp/ppcore.c.
- src/compiler/ppcomp.c configura as regras e hb_pp_setStdBase.
  src/compiler/hbmain.c chama hb_pp_reset no início do módulo. O reset
  limpa condições e regras não marcadas como padrão. Um include empilha
  um arquivo, sem criar um novo conjunto de regras. Em cross.prg o #ifdef
  aberto em open.ch foi alternado e fechado pelo próprio .prg.
- hb_pp_preprocessToken consome tokens, reconhece diretivas e mantém a
  pilha condicional. Há tratamento específico de pragmas, inclusive para
  blocos de texto. No caminho comum do Harbour, junta identificadores
  adjacentes, tenta definições, traduções e comandos nessa ordem. Cada
  família pode fazer várias substituições. Definições e traduções podem
  atravessar separadores de comando, como mostra a seção 36. Havendo
  mudança, o laço externo
  volta ao início e pode encontrar uma diretiva gerada. Há limites de ciclos.
  O comando casa a partir do início do comando, a tradução pode casar
  dentro da expressão. HB_PP_TOKEN_ISEOS e HB_PP_TOKEN_ISEOP em include/hbpp.h
  distinguem o limite da substituição e o término de padrões diretos e
  indiretos. HB_CLP_STRICT tem diferenças.
- doc/pp_prg.txt e src/pp/pplib.c tratam de instâncias criadas pelo programa.
  Em contexts.prg dois __pp_Init receberam regras distintas. __pp_Reset de
  uma instância preservou a outra. Esses contextos podem processar texto
  em execução, fora da AST da compilação original.

### O que as classes fazem

Em include/hbclass.ch, CREATE CLASS gera diretivas que trocam _CLASS_NAME_
e _CLASS_MODE_. ENDCLASS muda o modo para implementação. A declaração de
ViaSelf() também aciona __HB_CLS_DECLARE_METHOD, que instala um #xcommand
específico para a implementação de ViaSelf() em Esquerda. O nome da função
estática Esquerda_ViaSelf resulta de concatenação. Em cópia isolada,
mudar apenas a implementação para ViaOutra() acionou a regra genérica
e W0001 com -w3. Já o caso da seção 34 manteve declarações válidas e
alterou o despacho. Passar pela validação do PP não prova equivalência na VM.

No perfil observado de hbhttpd encontramos 52 diretivas indiretas
#xcommand METHOD, sendo 8 em core.prg, 36 em widgets.prg e 8 em log.prg.
tests/eshop.prg não gerou nenhuma. A contagem mede diretivas, não métodos.
Os quatro HRBs foram idênticos aos produzidos pelo compilador comum.

### Despacho dinâmico e política do módulo

INDIRETA Dois gera Eval de um bloco construído pelo operador macro a partir
de texto. O perfil padrão executou a chamada. -kn1 avisou sobre & e EVAL,
e -kn2 bloqueou a compilação. Em allow.prg a regra LIBERAR de allow.ch gera
#pragma ALLOWDYNAMIC(ON) no início do arquivo principal. A exceção é aceita
porque o PP já voltou ao módulo e o compilador ainda não iniciou o código.
O local de execução e o de autoria são distintos. Preservamos essa escolha
do programador. O índice deve consultar a política efetiva do compilador.

### Como observar e como prosseguir

O compilador comum com -p+ produz .ppt com substituições e concatenações.
A sonda opcional HB_PP_FLOW_TEST acrescenta ao registro da AST eventos
ordenados de reset, entrada e saída de includes, diretivas encontradas e
substituições. A condição registrada é anterior à diretiva. Encontrar uma
diretiva não prova que teve efeito. Os campos de origem apontam para
fragmentos físicos quando disponíveis. firstResult cobre apenas o primeiro
token do resultado e pode ser nulo. A sonda não reproduz todo o estado
nem relaciona cada token final a todos os seus antecessores.

```sh
python3 -B tests/ast/check_pp_flow.py
python3 -B tests/ast/pp_flow.py tests/ast/ppflow main.prg -D OUTRO
python3 -B tests/ast/pp_flow.py tests/ast/messages models.prg
```

Propomos vincular cada expansão aos tokens que ela produz,
incluindo concatenação e conversão em string. Manter separadas as execuções
por módulo e configuração, reunir os efeitos por intervalo físico apenas
ao preparar uma edição e reprocessar as unidades afetadas. A VM continua
necessária para estudar o despacho depois da expansão.

## 36. O limite de um comando e o limite de substituição podem divergir

A [prova independente](../../tests/ast/destino/README.md) usa o compilador
habitual com -p e -p+, sem a sonda do projeto. Na master c3ab0b9 e no fork,
o programa mínimo imprimiu 1 2 1 e, com -dOUTRO, 1 3 1. O primeiro número
vem de MOSTRAR antes dos includes. No teste mais longo da seção 35, os
resultados de use.ch ocupam as posições 2 e 6.

A explicação anterior omitiu uma condição importante. No modo testado,
hb_pp_processDefine e hb_pp_processTranslate percorrem tokens até
HB_PP_TOKEN_ISEOS. Um separador comum seguido de OutStd não interrompe
esse percurso. O fim da linha lógica ou um separador seguido de # o
interrompe. Já hb_pp_processCommand procura o comando na frente da lista.
Ver include/hbpp.h e src/pp/ppcore.c, especialmente hb_pp_preprocessToken.
O item 21 de doc/pp.txt discute essa diferença em relação ao Clipper.

1. O #xcommand direto guarda o resultado até o fim da linha lógica.
   O separador interno de TROCAR fica no resultado. Na expansão de TROCAR
   Dois, o comando produz #undef DESTINO seguido de #define DESTINO Dois.
   Ao voltar ao laço externo, o PP encontra # no início e processa a diretiva
   antes de substituir DESTINO pelo valor antigo. O #undef exige fim de
   comando após o identificador. O #define indireto termina no fim de
   comando, conforme HB_PP_TOKEN_ISEOP e hb_pp_tokenResultEnd.
2. Em `TROCAR Dois ; MOSTRAR`, LER() só aparece quando o segundo comando
   é expandido. A troca já aconteceu. O .ppt mostra TROCAR antes de LER().
3. Em `TROCAR Dois ; OutStd( LER(), hb_eol() )`, LER() já está na entrada.
   A tradução produz DESTINO() e a definição produz Um() antes que TROCAR
   seja expandido. MOSTRAR na linha seguinte já chama Dois().
4. Um único ponto e vírgula no fim da linha física continua a linha e
   desaparece como separador. O resultado fica com #undef DESTINO #define
   DESTINO Dois e falha com E0016. Com dois, sobra o separador necessário.

A ordem dos eventos do PP é indispensável para interpretar a origem.
Percorrer cada comando isoladamente em ordem textual daria um resultado
errado no terceiro caso. O teste sem #undef também mostra por que observar
apenas o retorno é insuficiente. A redefinição ainda funciona, mas gera W0002.

## 37. Contar exige ler o estado anterior antes de substituí-lo

Em tests/ast/contador/destino.prg, mantivemos TROCAR, MOSTRAR e LER()
da seção 36. AVANCAR usa quatro traduções explícitas de sucessor. O .ppo
contém as chamadas Um(), Dois(), Tres(), Quatro() e Cinco(). Essa tabela
é finita. Para testar incremento aritmético sem uma tabela, usamos
separador.prg e uma inclusão recursiva de contar.ch controlada por #if.

O detalhe decisivo neste par de testes é um separador de comando.

```harbour
#xcommand GRAVAR <n> => #undef CONTADOR ; #define CONTADOR <n>
#xcommand AVANCAR => ; GRAVAR ( CONTADOR + 1 )
```

Ao remover somente o primeiro separador de AVANCAR, hb_pp_processCommand
pode casar GRAVAR imediatamente na mesma passagem. O .ppt registra
`#define CONTADOR ( CONTADOR + 1 )`. A leitura seguinte encontra uma
definição circular e o compilador emite E0020. O caso falha.prg é gerado
pelo teste. Com o separador inicial, o laço de comandos encontra o fim
do comando. Ao processar o próximo, hb_pp_processDefine substitui CONTADOR
antes de GRAVAR. A primeira redefinição guarda `( 1 + 1 )`. Em contador.prg,
um #define para AVANCAR também permite expandir o valor antes da gravação.

hb_pp_condCompileIf usa hb_pp_calculateValue para decidir se entra de novo
no arquivo. A expressão continua crescendo na saída para OutStd. No quinto
passo o .ppo ainda contém quatro somas, embora o #if já saiba parar.
literal.prg usa uma tabela explícita para gerar os próprios tokens 1 a 5.
As quatro variantes imprimem os mesmos números. Comparar apenas stdout
ocultaria as diferenças. A recursão é um ensaio pequeno sujeito aos limites
de inclusão do PP. A sonda registrou entradas nas profundidades 2 a 6
e saídas na ordem inversa. O mesmo trecho físico gerou cinco expressões.

Para reproduzir em Linux a partir da raiz, escolha uma pasta de saída nova.

```sh
python3 tests/ast/contador/provar.py bin/linux/gcc resultados-contador
```

## 38. Capturar a grafia ou o valor expandido com o mesmo comando

O [exemplo mínimo](../../tests/ast/contador/fase.prg) isola a ordem de
expansão sem contador, recursão, #undef ou redefinição.

```harbour
#define ALVO 42
#xcommand CAPTURAR <x> => OutStd( #<x>, hb_eol() )
#xcommand IMEDIATO => CAPTURAR ALVO
#xcommand ADIADO => ; CAPTURAR ALVO
```

IMEDIATO imprimiu ALVO. ADIADO imprimiu 42. A regra introduz ALVO no
resultado do primeiro comando. No primeiro caso hb_pp_processCommand
casa CAPTURAR na mesma passagem e #<x> já produz uma string. No segundo
caso, o separador inicial encerra o encadeamento. O .ppt registra a
expansão de ALVO antes de CAPTURAR 42. O .ppo conserva o separador.
Não se deve generalizar para um argumento que já estava na entrada,
pois ele pode ser expandido antes do primeiro comando, como na seção 36.

Um uso possível é escolher a grafia ou o valor expandido ao gerar textos
de diagnóstico. Para o refatorador, inserir ou remover um separador que
parece redundante pode alterar strings observáveis pelo programa.

O item 21 de doc/pp.txt descreve o encadeamento e discute precedência.
Na master c3ab0b9, contrib/xhb/cstruct.ch usa um separador inicial
na regra END C STRUCTURE, seguido de continuação de linha. Isso não
estabelece a intenção do autor. Não encontramos nesses textos uma
explicação explícita do contraste acima. Não reivindicamos ineditismo.

No contador, a expressão contém inicialmente um token numérico. Cada
incremento parentetizado acrescenta quatro tokens. A quinta expressão
tem 17 tokens, excluídos espaços e o contexto de OutStd. #if calcula
um valor para decidir a inclusão. A expressão de saída segue até o
compilador. Os HRBs originais de separador.prg e literal.prg diferiam.
Com o mesmo nome de entrada, comparar.prg, e -l para omitir números de
linha, os dois HRBs foram idênticos byte a byte. Nesse teste o crescimento
no .ppo não implicou mais código executável para as somas constantes.
O resultado não mede tempo nem memória de compilação.

A reprodução da seção 37 agora verifica também fase.ppt, a saída de
fase.prg e a igualdade dos dois HRBs com -l. Testamos o compilador da
master c3ab0b9 e o do fork, ambos em Linux GCC.

## 39. O diagnóstico de circularidade também aparece em expansões finitas

Reunimos os testes de precedência, contador e limites em
[Quando o Harbour expande um nome e quando acusa circularidade](pp-expansion.md).
O pragma RECURSELEVEL ajusta o limite compartilhado. A proteção local por
família e o limite de includes são independentes. Uma redução que consome
um token por passo demonstrou por que o número de regras carregadas pode
mudar o diagnóstico. O índice deve registrar o perfil e o diagnóstico
observado, sem deduzir que toda ocorrência de E0020 a E0022 no PP prova
uma autorreferência. Corrigimos os exemplos nos manuais do fork.

## 40. Um token que só o pré-processador vê

O marcador de resultado `<@>` foi introduzido em 2010 para lidar com
regras circulares. A [seção 6 do estudo do PP](pp-expansion.md) compara
o efeito de inserir a marca no início, no meio e no fim de padrões.
Um separador pode adiar um comando. A marca pode impedir que ele case.
O pragma RECURSELEVEL limita as substituições. Os três efeitos são
distintos. O exemplo de hbfoxpro.ch mostra que outras traduções ainda
podem atuar no resultado marcado.

## 41. Uma origem no .ch e várias chamadas no programa

Pergunta que trouxe o estudo do estado de volta à refatoração. Se o PP
acumula chamadas em uma expressão, quantas edições são necessárias para
renomear uma das funções?

[total.ch](../../tests/ast/ppstate/total.ch) escreve Frete uma vez.
O PP guarda a chamada em TOTAL e amplia a expressão com outras parcelas.
O programa emite dois totais no perfil padrão e três com COM_TAXA.
A consulta agora agrupa em bySource as contagens por intervalo físico,
módulo, perfil e papel. As cinco chamadas são ocorrências na AST somadas
entre as duas compilações. Não representam cinco execuções de uma só versão.

Frete para CustoFrete exigiu duas edições, uma no .ch e outra na definição
em precos.prg. As saídas se mantiveram em 115 110 e 115 122 117. Em outra
cópia, a prévia restrita ao perfil padrão aceitou Transporte. No segundo
perfil o #define de total.ch redirecionou as chamadas para Taxa. O programa
compilou e imprimiu 107 114 109. A verificação de ambos os perfis identificou
COM_TAXA na divergência de HRB. Os dois cenários foram executados com
-gc0 e -gc3. O exemplo é sintético e não altera projetos do core.

```sh
python3 tests/ast/check_pp_state.py
python3 tests/ast/project_symbols.py tests/ast/ppstate main.prg precos.prg --profile - --profile COM_TAXA --find precos.prg Frete --preview CustoFrete
```

Retomar agora o problema da seção 34 nas tabelas da VM. O estudo da
genealogia dos tokens deve ajudar a localizar os nomes de métodos gerados
pelo PP. A enumeração de diretivas não precisa preceder esse trabalho.

## 42. O PP pode reconhecer a entrada e a saída de um bloco?

Sim, para uma sintaxe delimitada pelas próprias regras. Os
[dois exemplos completos](../../tests/ast/ppblocks/README.md) usam o
Harbour original e o fork. O executável hbpp independente rejeitou onze
entradas inválidas sem invocar o parser. Um END isolado deixou estado antigo,
controle que limita a conclusão. O PP não acompanha o fluxo da execução.

A sequência nomeada gerou HRB idêntico ao equivalente manual com -l. Uma
segunda pilha selecionou chamadas diretas de Varejo e Atacado. A prévia
de Varejo para PrecoNormal mudou apenas a entrada de COM PRECO e a
definição em tarifas.prg, preservando as duas chamadas derivadas. A prova
não exige alterações no compilador. Retomar a seção 34 e a investigação
das tabelas da VM quando encerrada esta exploração.

## 43. Conferir todos os ramos de uma união declarada

O [protótipo de MATCH](../../tests/ast/ppmatch/README.md) gera construtores
de hashes e verifica cobertura pelos nomes de variantes. Acrescentar apenas
Pendente em resultado.ch fez três MATCH antigos em dois módulos falharem.
Após corrigir os ramos, os exemplos rodaram com -gc0 e -gc3. Não há prova
de que o valor recebido pertença à união. Um tipo nominal exigiria mais
informação do que a lista de ramos e o hash fornecem.

O estado entre linhas foi consultado ao vivo com #stdout e em uma instância
isolada do PP. Cem níveis de SEQUENCE e de MATCH foram pré-processados,
compilados e executados. Um erro no nível 100 foi identificado. Os tempos
e as limitações estão junto ao experimento. Para refatoração, a declaração
de variante participa do construtor, das comparações e das verificações.
Não renomear apenas o texto gerado. A pendência de despacho da seção 34
continua registrada no roteiro.

## 44. Variantes homônimas em uniões distintas

O controle com Entrega e Reserva mostrou que a exaustividade de cada MATCH
continuava válida mesmo quando a função Via recebia a união errada. A chave
tipo continha apenas Cancelada nos dois hashes. A chamada selecionava o
ramo errado. A pergunta seguinte foi como separar a identidade usada na
comparação e a garantia estática do argumento.

## 45. Construtores gerados pela declaração

[O protótipo ampliado](../../tests/ast/ppmatch/README.md) gera os marcadores
de uma tradução por campo declarado, com registros independentes, valores
aninhados e variantes de zero a vários campos. A etiqueta de união agora
inclui a união e a variante. A comparação evita a colisão da seção 44.
A aplicação continua livre para passar uma Reserva a Via. O teste observa
NIL como consequência de não executar nenhum ramo, sem erro de tipo.

O próximo problema de refatoração é associar uma chave de hash à declaração
explícita de registro ou variante na qual foi gerada. A grafia sozinha
não determina a identidade e o PP não verifica argumentos entre funções.
As tabelas de métodos da seção 34 continuam no roteiro.

## 46. A decomposição em RAMO tem o escopo de uma regra do PP

O [experimento de decomposição](../../tests/ast/ppmatch/README.md)
preserva a cobertura e gera acessos posicionais a chaves literais. No caso
Area, os HRBs com -l e o mesmo nome de módulo foram idênticos aos da versão
manual. A reutilização do mesmo nome em cem níveis restaurou todos os
valores. Um #xuncommand de resultado vazio não removeu PM_DEFER. Repetir
os dois marcadores usados no resultado resolveu a limpeza nesta versão.

A escrita por um apelido alterou o hash. Um seletor homônimo também foi
traduzido. O modo opcional PM_EXPLICIT_FIELDS exige CAMPO( nome ) e preservou
o seletor no teste. Para o refatorador, é necessário distinguir declaração
de campo, escolha do nome posicional e usos do apelido. Não classificar o
apelido como LOCAL. Para obter escopo lexical genuíno, investigar suporte
do compilador antes de ampliar essa sintaxe.

O ensaio profundidade.py, com ramos simples sem decomposição, mediu medianas
de 23,28 ms para 100 MATCH aninhados e 125,69 ms para 200 nesta execução,
contra 9,33 e 42,80 ms na execução anterior da seção 45. A variação entre
execuções não isola uma causa. O custo de manter regras por nível merece
medição controlada antes de adotar a técnica. O trabalho da VM na seção
34 permanece pendente.

## 47. Contrato compartilhado e dependências incrementais

Em tests/ast/ppmatch/projeto, dominio.ch declara Pedido e Situacao.
Cada unidade importa as regras que usa. O PP cria estado por unidade e
o linker não publica declarações de outro PRG. A proteção de inclusão
evita duplicação na leitura direta e indireta em texto.prg. O main.prg
apenas chama funções e dispensa o contrato. O HBP define PM_EXPLICIT_FIELDS
para todo o projeto. Um MATCH verifica a lista visível naquela compilação,
sem provar a origem do hash recebido ou a validade de suas chaves.

Com -inc, acrescentar Pendente somente em dominio.ch deve invalidar os dois
MATCH. Em Linux, -head=full retornou 6 até os dois serem atualizados.
No original, -head=native imprimiu E0019 e retornou 0, inclusive ao corrigir
somente o primeiro módulo. FindNewerHeaders tratava falha na coleta via
-sm como ausência de dependência nova. No fork, a falha solicita compilação
real, que retorna 6 nos dois casos. O diagnóstico pode aparecer duas vezes.
Sem mudanças o alvo continua atualizado. Depois da correção dos dois ramos,
a fábrica pôde emitir Pendente e os consumidores produziram aguardando e 0.
Use -rebuild ao trocar flags ou se o rastreamento de dependências for incerto.
Bibliotecas já compiladas precisam ser reconstruídas também.

## 48. Quem depende do cabeçalho

No experimento da seção 47, com -inc, uma alteração válida em dominio.ch
regerou os arquivos C e objetos de fabrica, texto e total. O main permaneceu
intacto. Uma unidade adicional com inclusão em #ifdef desativado foi
recompilada em full e poupada em native. Sem mudanças nenhum dos dois modos
regerou objetos. A granularidade observada é o arquivo incluído. A análise
native ainda pode ler módulos que não serão recompilados.

## 49. Composição e evolução dos contratos

Em tests/ast/ppmatch/compostos, Resultado.Sucesso contém Situacao e
Situacao.Ativo contém Cliente. CONTEM declara as duas ligações. Cada MATCH
aberto controla suas próprias variantes. Alterar apenas o .ch acusa
Pendente em situacaoAtual ou Cancelado em res, conforme a união modificada.
A projeção confere a lista completa do registro. O PP rejeitou troca de
ordem, acréscimo, remoção e renomeação mantendo o padrão antigo.

Uma prova de perda de significado usa NOVO Cliente( "Ana", 21 ). Com
RECORD Cliente( idade, nome ) a chamada produz "idade" => "Ana" e
"nome" => 21. O programa imprime 21 Ana ao ler nome e idade. Inverter os
argumentos restaura Ana 21. Se as expressões tiverem efeitos colaterais,
permutar o texto pode alterar a ordem de avaliação. A refatoração terá
de verificar essa ordem. Outro controle aceitou um número no lugar do
registro. A relação declarada não prova o tipo do valor em execução.

### Síntese para retomar a AST

| Evidência | Implicação para a ferramenta |
| --- | --- |
| 35–41. Cada expansão pode usar um estado diferente. PPO mostra o resultado e PPT mostra as regras aplicadas. | Registrar unidade, inclusão, posição física e expansões de cada token. Uma edição pode afetar vários usos. |
| 37–42. Regras criadas e removidas guardam estado entre comandos. Expansões finitas também podem atingir o limite. | Reprocessar as unidades afetadas com suas opções reais. Guardar o erro quando não se obtém uma expansão completa. |
| 43–46. A pilha separa blocos. Apelidos podem colidir, escrever no hash e aumentar o custo em profundidade. | Distinguir o nome do padrão, a chave gerada e o receptor. Os tempos da seção 46 não isolam a causa. |
| 47–49. O contrato compartilhado detecta padrões antigos, mas construtores posicionais ainda compilam. | Indexar a associação entre campo e argumento e comparar valores observáveis antes e depois da edição. |

Congelamos aqui a sintaxe experimental. Retomar a seção 34 com o caso de
despacho alterado em execução, preservando também o novo contraexemplo dos
construtores. A compilação bem-sucedida sozinha não verifica essas mudanças.

## 50. END MATCH basta no uso normal

PM_CLOSE executa PM_ALL para o nível corrente, remove as regras temporárias
e restaura a pilha. Os exemplos dispensam VERIFICAR MATCHES. A bateria com
100 níveis passou no Harbour original e no fork. O diagnóstico opcional
pergunta se a pilha inteira está vazia, condição incorreta ao sair de um
MATCH interno. Sem fechamento o parser acusou E0017. Substituir END MATCH
por END ou ENDCASE aceitou um ramo ausente no teste. A checagem opcional
depois do bloco detectou os dois desvios. Este limite deve ser considerado
na futura análise das origens de comandos.

## 51. Mesmo resultado, outro método

O controle da seção 34 agora usa uma cópia temporária de hvmall.c e
classes.c. A sonda em tests/ast/dispatch_probe.h observa as duas rotas
de busca de mensagens em objetos em hb_objGetMethod. Consulta o quadro
depois de hb_clsValidScope, porque a resolução de escopo pode alterar a
classe e o índice. Para cada entrada resolvida registra chamador, linha,
classe do objeto, classe de busca, seletor e classe de origem (uiSprClass).
A VM distribuída pelo build permanece intacta.

No Linux/GCC, com o fork compilado e a partir da raiz, execute em pasta de
saída nova

    python3 -B tests/ast/check_messages.py
    python3 -B tests/ast/check_dispatch.py --out resultados

Em -gc0 e -gc3 observamos 19 envios de interesse e 18 valores de saída.
A escrita em Outra também conta como envio. A troca parcial de Especial:Valor
por ValorNovo mudou sete destinos para Esquerda. Ao atribuir 10 às duas
implementações antes de repetir o experimento, os sete destinos mudaram
novamente e todos os valores impressos se mantiveram.

O índice passou a registrar as assinaturas DECLARE de classe da amostra.
Na cópia coordenada, a seleção explícita de Esquerda, Direita e Especial
abrangeu três definições, cinco assinaturas e dez posições de envio.
Três expansões de read.ch partilham uma única dessas posições. A regra
LER VALOR continua com a mesma sintaxe externa. Só o seletor da expansão
mudou. Os acessos em Outra e a propriedade XHB ficaram intactos.
Dois ajustes adicionais estão codificados exclusivamente para esta amostra,
solto:Valor() e a string que chega a b:&msg(). Nenhum deles é deduzido da
execução para aplicação geral. Os registros de coordinated preservam
receptor, classe de busca e origem nos 19 eventos com os nomes esperados.

Limites do ensaio. O teste usa uma thread, com linhas estáveis e comparação
por ordem dos eventos. A sonda observa resolução de entradas, sem cobrir
todos os mecanismos de despacho nem garantir a execução do corpo até o fim.
O mesmo dono pode ainda ter outra implementação. Comportamento em caminhos
não executados continua desconhecido. O próximo passo é confrontar origens
compartilhadas antes de propor edições, separando decisões explícitas dos
casos em que há informação suficiente sobre os usos estáticos.

## 52. Plano de renomeação por seletor antes de editar

Na raiz compilada em Linux/GCC, cada comando escreve JSON na saída padrão.
O conjunto de proprietários é explícito. Repita --owner para incluir outras
definições. Informe os módulos e o perfil (-I e -D) de interesse.

    python3 -B tests/ast/selector_plan.py tests/ast/messages main.prg models.prg extension.prg -I contrib/xhb --owner Especial --rename Valor ValorNovo
    python3 -B tests/ast/selector_plan.py tests/ast/messages main.prg models.prg extension.prg -I contrib/xhb --owner Especial --owner Esquerda --owner Direita --rename Valor ValorNovo
    python3 -B tests/ast/selector_plan.py contrib/hbhttpd core.prg widgets.prg log.prg tests/eshop.prg -I contrib/hbssl --owner UHttpd --rename Run RunServer

O plano sempre é parcial e somente para consulta. Não aplique proposals
isoladamente. Os intervalos em bytes começam em zero e excluem o fim.
Cada proposta informa o texto original, substituição, linha, SHA-256 e usos
indexados. impacts mostra candidatos do nome antigo antes e após retirar
as definições selecionadas. Uma lista vazia significa falta de candidato
no modelo. Não estabelece o comportamento completo da VM.

Ao selecionar apenas Especial, o plano prevê a queda para Esquerda e aponta
três conflitos. Duas posições misturam destinos e uma regra de read.ch
alimenta três envios. Selecionando as três definições, há 18 posições
candidatas, sem conflito indexado. Os dois casos em review continuam
exigindo decisões específicas. O teste check_dispatch.py usa as propostas
na cópia temporária, ajusta explicitamente SOLTO e a string do exemplo e
repete a comparação dos 19 envios e 18 resultados da seção 51. Escolher
ViaSelf como destino de Especial detecta um nome herdado em uso.

No servidor, core.prg linha 37 é a declaração. A implementação na linha 68
chega como UHTTPD_RUN sem origem física do nome da rotina. Ambos são
registrados separadamente. O envio OSERVER em tests/eshop.prg fica em
review. Não houve edição nem execução do servidor. A próxima investigação
é preservar origens dos fragmentos de identificadores concatenados no PP.

Limites. A ferramenta observa os usos de mensagens reconhecidos pelo índice,
sem garantir todas as expansões possíveis, outros papéis de um token,
perfis alternativos ou despacho dinâmico. A detecção de nomes em uso cobre
a hierarquia indexada. A revisão de ADDMETHOD é conservadora. Um evento
dinâmico em review não afirma que seu valor é o seletor pesquisado.

## 53. A origem do texto e o nome que a regra consumiu

A rotina UHTTPD_RUN da linha 68 de contrib/hbhttpd/core.prg é produzida
com UHttpd da linha 33, o sublinhado de include/hbclass.ch linha 128 e
Run da declaração na linha 37. A hipótese de que o sufixo vinha diretamente
do corpo estava errada. O comando gerado por __HB_CLS_DECLARE_METHOD
consome o Run da linha 68 como literal do padrão. Alterar apenas a origem
do texto resultante perderia a segunda posição.

A sonda registra os dois lados de cada concatenação antes de destruir
os tokens. Cada junção aponta para origens físicas ou junções anteriores.
A AST mantém os fragmentos separados de source. Uma folha só ganha posição
se os bytes do arquivo conferem desconsiderando caixa ASCII. Preservamos
também a composição ao converter um identificador em string. Nos exemplos
de ASSIGN e PROPERTY, _ e F vêm dos cabeçalhos e Valor vem dos respectivos
PRGs. Isso não habilita automaticamente a edição de propriedades.

A segunda passagem do casamento registra literais consumidos. O plano usa
a relação apenas para o padrão METHOD que resulta em DECLARED no hbclass.ch
deste checkout, com proprietário, separador e seletor reconhecidos, sufixo
originado na declaração indexada e ocorrência consumida única por módulo.
Outros formatos ou origens ambíguas continuam em revisão. Não se recorta
o nome da função por busca de texto. A instrumentação é exclusiva da sonda.

Na raiz compilada em Linux/GCC, execute os comandos da seção 52 e

    python3 -B tests/ast/check_messages.py
    python3 -B tests/ast/check_dispatch.py
    python3 -B tests/ast/check_pp_flow.py
    python3 -B tests/ast/check_symbols.py
    sh tests/ast/complex.sh

Em cópias temporárias, RunServer gerou UHTTPD_RUNSERVER e o plano inverso
reencontrou as duas posições. A matriz atribuiu nomes distintos a 26 pares
de registro e corpo em 52 posições, inclusive a métodos Paint homônimos.
A segunda análise conferiu as referências de função e as rotinas geradas.
As comparações de HRB confrontam a sonda com o compilador normal sobre o
mesmo fonte. Não comparam o original com o renomeado. O servidor não foi
executado. O receptor OSERVER em tests/eshop.prg continua sem resolução.

Em tests/ast/messages a troca de ViaSelf por ViaOrigem alterou cinco
posições e preservou os 18 resultados em -gc0 e -gc3. O ensaio de Valor
da seção 51 continuou comparando 19 envios. Próximo caso para investigar
é a origem dos receptores sem classe declarada, incluindo a fronteira
entre anotar explicitamente o receptor e isolar o despacho dinâmico.

## 54. Receptor explícito entre módulos e parâmetros de bloco

No exemplo real, tests/eshop.prg usa LOCAL oServer e depois atribui
UHttpdNew(). A fábrica retorna UHttpd(). Não inferimos o receptor.
Em uma cópia, AS CLASS UHttpd sozinho gerou W0025 com -w3 e impediu geração
com -es2. Usamos um cabeçalho tests/http_api.ch com a assinatura pública

    DECLARE UHttpd Run( hConfig )

Antes de Main, incluímos esse cabeçalho. A variável passou a ser

    LOCAL oServer AS CLASS UHttpd

O HRB do consumidor, com -l, ficou idêntico ao original antes da renomeação.
O plano passou a incluir declaração e corpo em core.prg, assinatura no .ch
e envio no consumidor. RunServer compilou nos quatro módulos com -w3 -es2.
O plano inverso reencontrou quatro posições. Não executamos o servidor e
não alteramos contrib. O teste gera as cópias a partir do projeto real.
A interface declarada é mínima. O compilador também aceitou uma declaração
apenas de cError com a mesma chamada Run. Não há comprovação de contrato
completo. O modo HB_CLS_NO_DECLARATIONS de hbclass.ch pode remover as
anotações no PP e exige análise do perfil efetivamente usado.

Nos blocos, o parser descartava szFromClass e a geração de código recriava
o tipo com nome NULL. A falha de compilação foi reproduzida com -w3 no
original e no fork anterior. O novo caminho preserva o nome até a criação
do parâmetro nas duas formas de bloco. A API anterior continua disponível.
O controle com classe desconhecida agora produz W0025 nos dois casos.
O índice respeita o sombreamento dos parâmetros e as capturas testadas.
O primeiro Self dos blocos registrados por AddInline mantém o dono da classe.

O programa receivers/block.prg imprime 10 20 20 21 10 10 com -gc0 e -gc3.
O último 10 resulta de passar Leitor ao bloco anotado para Outro. A classe
declarada delimita a busca estática e não determina a instância da VM.
Um plano sem pendências conhecidas ainda é uma prévia. Antes de automatizar
essa edição, precisamos definir como detectar a passagem de outro tipo
na fronteira do bloco sem inferir tipos arbitrários.

A estrutura interna HB_CBVAR mudou. No build incremental reaproveitou-se
exproptb.o antigo. Recompile o compilador e o hbmk2 por inteiro antes dos
testes. A partir da raiz no Linux/GCC, use

    make -B -j4 HB_BUILD_CONTRIBS=no
    python3 -B tests/ast/check_receivers.py --out resultados54
    python3 -B tests/ast/check_messages.py
    python3 -B tests/ast/check_dispatch.py
    python3 -B tests/ast/check_symbols.py
    sh tests/ast/complex.sh

## 55. Contratos de argumentos antes da execução

O experimento compara declarações AS CLASS no projeto compilado em um
perfil. A ferramenta separada lê a AST e usa a resolução de rotinas
estáticas e públicas dos módulos informados. Não injeta testes no programa.
A análise tem custo no build, inclusive a compilação da sonda. Na raiz do
fork compilado em Linux/GCC, execute

    python3 -B tests/ast/check_arguments.py
    python3 -B tests/ast/argument_contracts.py tests/ast/arguments main.prg models.prg service.prg --level warn
    python3 -B tests/ast/argument_contracts.py tests/ast/receivers block.prg --level error

O nível off é padrão e pula a análise. warn registra divergências em JSON.
error retorna 1 quando há divergência, para encadear com && antes do build.
Falhas da ferramenta também podem retornar erro. Estes níveis pertencem
ao verificador externo. O compilador normal não os aplica automaticamente.

A regra avalia o argumento variável pela classe explicitamente declarada.
Uma classe igual ou derivada satisfaz o contrato estático. Na hierarquia
indexada, classes sem relação conhecida e sem descendente comum produzem
mismatch. Isto sinaliza uma divergência de declarações no perfil analisado.
Não prova qual será o valor. A presença de um descendente comum, inclusive
em herança múltipla, deixa o caso para revisão. A lista de classes pode
estar incompleta. Uma base desconhecida ou diagnóstico do índice reduz
a cobertura. Não há inferência a partir do inicializador de um objeto.

Para Eval a assinatura vem do bloco literal ou do inicializador literal de
um LOCAL usado só como alvo direto de Eval na rotina. Se o bloco for
reatribuído ou passado por referência, o protótipo não assume a assinatura
inicial. O teste também verifica a captura e o sombreamento de parâmetros.
A análise não substitui a política de isolamento de Eval. Métodos, chamadas
calculadas e rotinas externas sem corpo indexado não recebem validação
geral. review não bloqueia e o relatório não é inventário de todos os usos.

Com -w3 -es2 a amostra compilou e executou em -gc0 e -gc3. Três divergências
nas linhas 15 a 17 de main.prg foram aceitas pelo compilador e detectadas
pela AST. Os HRBs dos três módulos permaneceram idênticos. Uma regra de
types.ch gerou duas chamadas a Consulta com uma origem de função e duas
origens de argumentos em main.prg. Só uma apresentou divergência.
No programa da seção 54, o último Eval foi marcado corretamente. Em quatro
módulos de hbhttpd, os 38 eventos registrados foram Eval sem assinatura
resolvida. Esse número mede uma lacuna de cobertura. Não demonstra que os
contratos do servidor estejam corretos. O servidor não foi executado.

## 56. Primitivas, declarações e os limites da tipagem histórica

O ChangeLog.txt registra a remoção da verificação que emulava a pilha da
VM e, em 12 de maio de 2023, uma correção em código de tipagem inacabado.
A referência histórica a HB_COMP_STRONG_TYPES não corresponde a um modo
ativo em src ou include desta base. Existem diagnósticos específicos,
como o de parâmetros de gettext em include/hbexprb.c. A presença de
constantes de avisos não prova que haja validação geral.

Em tests/ast/primitives, o compilador original e o fork sem -kt aceitaram
os dois módulos com -w3 -es2 e geraram HRBs idênticos entre si. A amostra
imprime texto invalido 5 abc e depois .F. 20261217 42 0. Há oito divergências
de contrato no código. Uma inicialização, quatro reatribuições, uma chamada
entre arquivos via .ch, um Eval e um retorno. A regra CALCULAR tem duas
expansões. Apenas a que usa o argumento c conflita com o parâmetro NUMERIC.
Os usos de variável são comparados pela declaração, sem propagar valores.

O novo verificador externo primitive_contracts.py lê LOCAL, parâmetros
das implementações, blocos e retornos explicitados em DECLARE no módulo.
Trata NUMERIC, CHARACTER (também STRING), LOGICAL, DATE e TIMESTAMP.
Uma chamada direta pode fornecer tipo por retorno declarado. Não há
análise de todos os caminhos, mutações por referência, retornos implícitos,
métodos, validação de arrays ou resolução geral de macros. NIL, expressões
sem classe de valor conhecida e atribuições compostas ficam em revisão
nos casos cobertos. A falta de anotação pode excluir o caso da análise.
Nos quatro módulos de hbhttpd houve só 38 Eval sem assinatura resolvida.
Não houve cobertura de contratos primitivos nessa amostra do servidor.

Na raiz compilada em Linux/GCC, execute

    python3 -B tests/ast/check_primitives.py
    python3 -B tests/ast/primitive_contracts.py tests/ast/primitives main.prg service.prg --level warn

O padrão off não inicia a análise. warn relata em JSON. error retorna 1
para divergências, permitindo encadear com &&. É uma etapa de build e não
insere verificações no executável. O sinalizador nativo de retornos -kt
do fork permanece independente. Com -kt1 o retorno literal incompatível
gera W0037, que -es2 promove a falha. Com -kt2 gera E0082 e os retornos
desconhecidos podem executar __HBRETCHECK na VM, com custo em execução.

### Data e hora

Na base o lexer aceitava TIMESTAM mas não TIMESTAMP por limitar a grafia
a oito caracteres. DATETIME e TIMESTAM entravam como AS_DATE. O -kt2
anterior rejeitava o próprio literal de data e hora como retorno de
DATETIME. O fork aceita o nome inteiro, distingue o contrato escalar T
de D com -kt e preserva a grafia na sonda. No experimento DATETIME é
sinônimo de TIMESTAMP. O modo normal mantém o código de tipo histórico D
na gramática. A distinção não foi estendida aos elementos de array.
Os dois controles dinâmicos em timecheck.prg produziram erro 3098 nas
direções esperadas em -gc0 e -gc3. Atualizar o compilador e a RTL juntos.

HASH, POINTER, SYMBOL, ANYTYPE e USUAL compartilham AS_VARIANT. A sonda
preserva a grafia sem atribuir garantia de tipo a essas declarações.
Uma futura camada nominal tem de separar a identidade do domínio do tipo
de armazenamento. A verificação atual não distingue dois IDs numéricos.

## 57. Identidade nominal com representação numérica

A amostra em tests/ast/nominal usa um .ch comum aos dois módulos. DECLARE
TYPE gera regras de AS e NOVO para cada nome. O PP entrega AS NUMERIC e
uma expressão entre parênteses ao compilador. BASE NUMERICA explicita
a saída do domínio. A regra precisa ser incluída antes dos usos.
HB_NOMINAL_TEST registra na sonda a origem do nome na declaração e a
ocorrência que acionou a regra. No projeto analisado, a identidade é o
arquivo físico e intervalo em bytes, dentro de um perfil. Ela deve ser
recalculada após editar. Nomes iguais em dois .ch diferentes não unificam.
O mesmo .ch em dois módulos compartilha identidade.

ADDITIVE é uma escolha experimental por tipo. Para Dinheiro permite somar
e subtrair dois valores desse mesmo tipo. IDs não habilitam aritmética.
Multiplicação, escala, divisão, arredondamento, moedas e validação da faixa
não foram definidos. Os valores de Dinheiro do exemplo representam centavos.
A implementação não garante que sejam inteiros, positivos ou exatos.
NOVO exige NUMERIC conhecido nos casos verificados. Extrair o número e
construir outro tipo explicitamente é possível e fica sob controle do autor.

Em Linux/GCC na raiz compilada, rode

    python3 -B tests/ast/check_nominal.py resultados57
    python3 -B tests/ast/nominal_contracts.py tests/ast/nominal main.prg service.prg --level error

A primeira linha requer uma pasta de resultados nova. A segunda verifica
o projeto informado. off é padrão, warn relata, error devolve código 1 para
violações identificadas. O verificador é uma etapa externa. Use && antes
de hbmk2 para interromper a construção. Erros de ferramenta também podem
retornar um código diferente de zero. O compilador comum aceita a inversão
de dois IDs porque o PP já apagou os nomes. O JSON indica que a análise
é parcial. Revisões não bloqueiam. O escopo é um protótipo para rotinas
diretas, parâmetros de implementação, assinaturas simples em .ch, locais,
atribuições, operadores e retornos. Não cobre todos os fluxos de controle,
métodos, blocos, expressões compostas, escrita por referência ou macros.
Não use ausência de erros como prova geral de segurança.

Os HRBs de main e service com -l coincidiram byte a byte com os de plain/
e com a compilação do exemplo no Harbour original. Nos modos -gc0 e -gc3
a VM mostrou N para os três valores e 1525 centavos. O controle em once.prg
incrementou o contador só uma vez. O ensaio fez nove edições físicas em
três arquivos para renomear Dinheiro em Centavos, deduplicando referências
do cabeçalho e incluindo a declaração. Nova análise, HRBs e saídas foram
conferidos. A transformação ocorreu só em cópia temporária, sem editor geral.

## 58. Intervalos numéricos sem validação oculta

Em tests/ast/nominal/ranges, domain.ch declara Percentual de 0 a 100 e
Temperatura de -10 a 40. REQUIRE RANGE é um protótipo de intervalo fechado.
Os limites são literais decimais inteiros com sinal opcional de menos,
até dez dígitos, dentro de 32 bits com sinal. Os valores podem ser fracionários.
Não implementamos predicados arbitrários ou contratos completos de Eiffel.

NOVO exige valor verificável no subconjunto analisado. A sonda lê os limites
da declaração ativa no PP. Verifica literais numéricos, sinais, parênteses
e soma, subtração ou multiplicação de inteiros quando todos os intermediários
cabem em 32 bits com sinal. 60 + 50 gera outside-range com valor 110. Uma
divisão ou chamada sem valor conhecido pede validation-required, mesmo se
o retorno for declarado NUMERIC. Uma atribuição direta de origem desconhecida
a um destino limitado também exige validação nos casos tratados.

VALIDAR Percentual( entrada ) gera uma chamada explícita a PMRangeCheck,
definida em validate.prg. A entrada é avaliada uma vez. O exemplo usa
BEGIN SEQUENCE e RECOVER para tratar Break com o nome do domínio quando
o valor não é numérico ou está fora dos limites. Use o tratamento mostrado
ao chamar VALIDAR. O exemplo não converte strings nem substitui valores.
Em -gc0 e -gc3, zero, 100 e 12.5 passaram. -1, 101, a string 50 e NIL
foram capturados. Cada execução incrementou o contador uma única vez.

O HRB de static.prg com -l coincidiu com plain.prg e não contém o símbolo
do validador. Trocar apenas o máximo de 100 para 99 invalidou o literal
100 na análise. O compilador convencional continua apagando os nomes.
A verificação estática depende do analisador externo, em modo error para
bloquear o build. A validação explícita roda também no Harbour original.
Ela introduz o custo de uma chamada e comparações onde for escrita.

As restrições da seção 57 continuam aplicáveis. O protótipo não garante
o intervalo de todo valor recebido por parâmetros, modificado por referência
ou produzido por código dinâmico. Tipos limitados não habilitam ADDITIVE
nesta sintaxe, pois uma soma pode deixar a faixa. Para somar percentuais,
extraia os valores explicitamente e valide o resultado.

Na raiz do fork compilado em Linux/GCC, use

    python3 -B tests/ast/check_ranges.py resultados58
    python3 -B tests/ast/nominal_contracts.py tests/ast/nominal ranges/main.prg ranges/validate.prg ranges/cotar.prg ranges/desconto.prg --level error

O primeiro comando requer uma pasta nova. Para rodar a amostra com Harbour
no PATH, entre em tests/ast/nominal e execute

    hbmk2 ranges/main.prg ranges/validate.prg ranges/cotar.prg ranges/desconto.prg -gtstd -w3 -es2 -opercentual && ./percentual

### 58.1 — Chamadas entre módulos e tempo de refatoração

O exemplo agora liga Main, Cotar, Desconto e PMRangeCheck em quatro PRGs.
api.ch declara os contratos, domain.ch define os tipos e nominal.ch fornece
as regras. Trocar o limite superior para 99 em domain.ch acusa 100 em
main.prg. Passar Temperatura(20) de Cotar para Desconto acusa o primeiro
argumento em cotar.prg, embora 20 pertença aos dois intervalos.

check_ranges.py também cria até 96 consumidores pequenos em uma cópia.
Mede cinco análises completas por tamanho com o analisador já construído,
sem cache de AST, sem incluir geração das amostras, compilação ou link.
Medianas locais de 25,28 ms (4), 106,96 ms (20) e 480,14 ms (100).
Com 100 módulos foram 500 referências expandidas. A edição por origem
física incluiu a declaração e tocou 109 pontos em 101 arquivos em 9,71 ms.
Uma segunda análise levou 479,49 ms. Depois foram compilados e ligados
os 100 módulos e executada a cadeia principal. Os consumidores sintéticos
são compilados, mas não invocados. Não é uma medição de aplicação real.

A saída do caso inválido muda de Percentual para Porcentagem porque
VALIDAR usa #<name> como argumento de Break. Uma comparação desse texto
pelo consumidor pode mudar o fluxo. Tratar como efeito observável na
prévia de refatoração. A experiência não autoriza renomeação automática
sem revisão. Um código de erro estável independente do nome merece teste.

Para os próximos experimentos, incluir chamadas entre PRGs, declaração
compartilhada, controle negativo e tempos de busca, edição e reanálise.
Medir em aplicação real também, incluindo uma edição local que não afete
outras unidades, antes de concluir sobre latência interativa.

### 59 — Índice incremental de rotinas na hbtip

    python3 -B tests/ast/check_incremental.py
    python3 -B tests/ast/check_symbols.py

Project aceita cache=ModuleCache() reutilizado durante uma sessão.
Por PRG e perfil, mantém AST, ocorrências, eventos locais, dependências
observadas pelo PP e HRB. Confere SHA-256 dos arquivos lidos e descarta
o cache quando mudam os nomes nas raízes de busca. Reconstrói os vínculos
globais mesmo para chamadores sem edição. O teste altera encoder.prg antes
de mail.prg e verifica a perda e a recuperação do vínculo entre eles.

Em uma cópia dos 18 PRGs enumerados em hbtip.hbp, mudar TIP_RW de 2 para
3 invalida ftpcli e smtpcli. Só o HRB de ftpcli muda. O teste compara
índices, origens, fontes e HRBs com uma análise nova em cada etapa.
Uma execução local levou 162 ms para a edição de encoder, 309 ms para
mail e 336 ms para tip.ch, contra 2176, 2233 e 2277 ms completos.
Sem edição, reconstruir o índice ainda levou 164 ms. Uma busca no índice
pronto levou 0,076 ms. A prévia com recompilação dos PRGs e comparação
de HRBs normalizados levou 176 ms. Medidas individuais, sem linkedição.

Escopo experimental com raízes planas, arquivos estáveis durante a leitura,
mesmo compilador e ambiente. Descartar a sessão para mudanças de ambiente,
links simbólicos, buscas em subdiretórios ou entradas externas ao rastreio
do PP. Não usar para fontes dependentes de relógio. A lista de módulos e
os perfis são explícitos. O teste usa -n -m -w0 e os includes de hbssl
e Harbour. Não reproduz o build completo do hbmk2.

A prévia de tip_GetEncoder cobre cinco pontos de encoder.prg e mail.prg.
O teste registra separadamente DYNAMIC tip_GetEncoder em hbtip.hbx.
O índice de PRGs não acompanha automaticamente essa exportação nem os
consumidores externos. Não aplicar essa prévia como migração de API.
As fontes originais da biblioteca permanecem intactas.

### 60 — Vínculos incrementais e exportações

    python3 -B tests/ast/check_symbols.py
    python3 -B tests/ast/check_incremental.py
    python3 -B tests/ast/check_link_scale.py

ModuleCache retém referências por módulo e perfil. Recalcula os vínculos
se o módulo foi recompilado ou se mudou a lista de módulos candidatos
de algum nome usado, inclusive nomes antes sem destino. A sessão ainda
percorre nomes e reúne os índices parciais. Valem os limites da seção 59.
Apenas rotinas diretas e variáveis já cobertas pelo índice. Não há análise
incremental de assinaturas ou de despacho de métodos neste teste.

Em hbtip a edição de encoder.prg recompila só ele e atualiza também os
vínculos de mail.prg. A alteração de tip.ch afeta ftpcli e smtpcli.
A comparação com reconstrução independente inclui referências, origens,
conflitos, definições públicas, exportações, fontes e HRBs.
A busca associa a rotinas públicas as linhas DYNAMIC de nome único em
*.hbx na raiz. A prévia CLI lista regenerateHBX. A leitura é textual,
sem avaliar condicionais, listas, macros ou consumidores externos.
Em cópia descartável, após as duas edições, hbmk2 -hblib -hbx=hbtip.hbx
reconstrói a biblioteca com os PRGs e os três arquivos C. A diferença
dos conjuntos de nomes exportados é apenas a substituição de tip_GetEncoder
por tip_ResolveEncoder. Não se edita o HBX gerado. Uma API pública ainda
pode ter clientes fora do projeto.

Na xhb, 42 PRGs do manifesto, o ensaio troca hb_ArrayBlock em arrayblk.prg.
Apenas esse módulo foi reanalisado e religado no índice. Medianas e picos
dependem da máquina. Em nove atualizações sem edição a mediana foi 18 ms.
As três acima de 140 ms incluíram 133 a 164 ms de coleta da geração 2
do Python, medidos via gc.callbacks, sem desativar a coleta. A edição levou
21 ms nessa execução e 225 ms em outra. Não há garantia de latência.
O pico de RSS do processo Python no Linux foi 96,7 MiB após indexar e
101,2 MiB após a edição, antes da comparação completa, com o índice anterior
ainda vivo. Não inclui processos filhos. O experimento compara o índice
de PRGs e não executa a biblioteca xhb.

### 61 — Busca persistente e reaproveitamento da AST

A partir da raiz do clone, em Bash com as ferramentas Linux/GCC compiladas

    modules=( $(grep -E '^[A-Za-z0-9_]+\.prg$' contrib/hbtip/hbtip.hbp) )
    python3 -B tests/ast/disk_index.py ../tip.sqlite contrib/hbtip "${modules[@]}" -Icontrib/hbssl --create
    python3 -B tests/ast/disk_index.py ../tip.sqlite contrib/hbtip "${modules[@]}" -Icontrib/hbssl --find encoder.prg tip_GetEncoder

O exemplo usa a lista simples da hbtip. Para variáveis locais passe também
--owner com o nome da rotina. A busca consulta uma linha SQLite comprimida
por símbolo. Não restaura ASTs nem gera patches. Mantém as limitações de
Project.find, incluindo a indicação de análise incompleta. Refaça --create
se as entradas mudarem. A publicação usa troca atômica do arquivo local.
Manter o banco fora das raízes de fontes e includes.

check_disk_index.py mede nove consultas com validação de conteúdo por SHA-256.
Na hbtip (18 PRGs) o banco ocupou 598016 bytes e a mediana foi 2,216 ms.
Na xhb (42 PRGs) foram 1232896 bytes e 3,029 ms. Uma consulta em processo
novo levou 57 e 68 ms respectivamente, incluindo a inicialização do Python.
O sistema pode ter arquivos em cache. A criação inicial levou 2,01 e 4,16 s
sem contar a construção do compilador instrumentado. Os testes comparam as
buscas ao vivo e em disco, alteram arquivos com tamanho e data preservados,
adicionam um include que oculta outro e variam o perfil e a lista de módulos.

Escopo experimental em máquina local, fontes estáveis durante a operação,
ferramentas e ambiente fixos e diretórios planos como na etapa 59. Mudanças
no compilador instrumentado, links, relógio ou ambiente fora do manifesto
exigem reconstrução manual. O inventário de diretórios é conservador e
pode invalidar por adição de um arquivo irrelevante.

check_semantic_cache.py usa o cache de AST em memória para métodos e tipos
nominais. Recalcula os resultados semânticos do projeto. No servidor hbhttpd
a troca de Add por WriteEntry em log.prg reprocessou somente esse módulo.
A alteração de domain.ch reprocessou main, cotar e desconto, poupando validate.
Os testes também mudam a ordem de resolução por herança e uma tradução em
read.ch. Os relatórios consultados coincidiram com os de uma análise nova.
A persistência de métodos e contratos e a atualização parcial do SQLite
continuam em aberto.

### 62 — Reabrir e atualizar rotinas, métodos e contratos

Em Bash a partir do clone compilado em Linux/GCC

    mkdir -p ../probe62
    sh tests/ast/build-probe.sh "$PWD/../probe62" --nominal
    modules=( $(grep -E '^[A-Za-z0-9_]+\.prg$' contrib/hbtip/hbtip.hbp) )
    args=( ../tip62.sqlite contrib/hbtip "${modules[@]}" -Icontrib/hbssl )
    python3 -B tests/ast/reopen.py "${args[@]}" --update --probe ../probe62/bindings
    python3 -B tests/ast/reopen.py "${args[@]}" --method Encode
    python3 -B tests/ast/reopen.py "${args[@]}" --find encoder.prg tip_GetEncoder
    python3 -B tests/ast/reopen.py "${args[@]}" --contracts
    python3 -B tests/ast/check_reopen.py

Use um banco novo para a etapa 62. --probe executa o analisador local
de confiança. Sem essa opção o teste o constrói a cada atualização.
O banco contém AST, vínculos, origens, HRBs e relatórios comprimidos.
Trate-o como código do projeto. Não o distribua com os executáveis.
As consultas validam as entradas e leem só o relatório solicitado.
Valem as hipóteses da etapa 61, perfil único, fontes estáveis durante
cada operação e ambiente de compilação controlado.

O teste inicia um processo por atualização. Na hbtip os tempos totais
com o analisador pronto foram 3031 ms para criar, 69 sem alterações,
769 ao deslocar posições em encoder.prg e 987 ao mudar TIP_RW em tip.ch.
O último caso reprocessou ftpcli e smtpcli, sem mudar nenhuma linha de
resultado das buscas. A alteração afeta o código gerado. A escrita dos
resultados é diferencial. Ainda se restauram as árvores de todas as
unidades e se recalculam os vínculos globais após uma edição.

check_reopen.py sobrepõe nominal/mixed a uma cópia de nominal/ranges.
Em cinco PRGs troca Politica:Limitar por Conferir, inclusive na tradução
de regra.ch, e Desconto por CalcularTaxa, inclusive na assinatura de api.ch.
Os planejadores ainda leem as fontes ao vivo. Só a cópia de teste recebe
as edições. Os resultados consultados no SQLite são confrontados com
passagens independentes. O programa mantém a saída com -gc0 e -gc3.
Reduzir o limite em domain.ch produz outside-range. Um erro no último
módulo força rollback. A consulta rejeita fontes divergentes e, restaurados
os originais, recupera o relatório anterior sem recompilar.

### 63 — Dependências semânticas entre módulos

    python3 -B tests/ast/check_dependencies.py
    python3 -B tests/ast/check_reopen.py
    python3 -B tests/ast/check_semantic_cache.py
    python3 -B tests/ast/check_messages.py
    python3 -B tests/ast/check_nominal.py

O comando de atualização da seção 62 distingue rebuilt (PRGs que voltaram
ao compilador) de analyzed (módulos cujos corpos foram reanalisados).
O índice guarda um resumo por módulo, incluindo declarações, parâmetros,
candidatos por nome, origens, registros de classes, envios e diagnósticos
nominais. Uma edição local preserva os resumos dos demais módulos. Quando
uma rotina muda de nome ou assinatura, a análise inclui os módulos que
referenciam esses nomes, inclusive os que antes não encontravam destino.
As referências de declarações compartilhadas também contam. Para métodos,
a seleção por nome pode incluir classes homônimas. Mudanças no grafo de
herança ainda restauram todos os corpos. A comparação das assinaturas cobre
os tipos reconhecidos pelo verificador nominal e pode invalidar também por
deslocamento de DECLARE. Mantêm-se as limitações das seções 61 e 62.

Cada atualização do ensaio roda em um processo novo. Os testes comparam
todas as respostas descomprimidas de symbols e semantic com outro banco
criado do zero. Essa equivalência avalia o cache, sem provar que o
analisador resolve todas as formas de despacho de Harbour. O ensaio de
tip_GetEncoder altera o corpo deliberadamente em uma cópia temporária
e depois acrescenta um parâmetro. Não se trata de migração da biblioteca.

Medições individuais em Linux/GCC com o analisador já construído. Tempo
total inclui inicialização. Pico em MiB pelo VmHWM do Python, sem filhos.

| Mudança em hbtip | Corpos analisados | Incremental / completo (ms) | Pico incremental / completo (MiB) |
| --- | --- | --- | --- |
| Corpo de tip_GetEncoder | encoder | 320 / 3064 | 41,9 / 68,2 |
| Parâmetro adicional | encoder, mail | 367 / 3090 | 45,0 / 70,2 |
| Remoção do nome | encoder, mail | 347 / 3024 | 45,0 / 70,4 |
| Reintrodução do nome | encoder, mail | 353 / 3009 | 45,0 / 71,2 |
| TIP_RW em tip.ch | ftpcli, smtpcli | 651 / 3005 | 46,2 / 70,1 |

O teste de contrato muda apenas o parâmetro de Desconto de Percentual
para Temperatura. A chamada em cotar.prg passa a produzir argument-1.
Na amostra de classes, uma troca de seletor analisa dois módulos em
três. A troca de classe base analisa os três. Nestes projetos pequenos
o pico de memória incremental ficou até ligeiramente acima do completo.

O custo restante inclui ler todos os resumos, percorrer os nomes e
reconstruir os relatórios para comparar com o SQLite. Um próximo teste
pode indexar consumidores por nome e atualizar apenas os relatórios
afetados, mantendo a comparação integral como controle.

### 64 — Prévia conjunta de função, método e tipo nominal

Na raiz do clone compilado em Linux/GCC, prepare uma cópia de teste.
O perfil é explícito. Os fontes lidos precisam estar estáveis.

    tmp=$(mktemp -d)
    cp -R tests/ast/nominal/ranges "$tmp/projeto"
    cp tests/ast/nominal/mixed/* tests/ast/nominal/nominal.ch "$tmp/projeto/"
    sed -i 's@../nominal.ch@nominal.ch@;s/TO 100$/TO 100 ERROR ID Percentual/' "$tmp/projeto/domain.ch"
    mkdir "$tmp/probe"
    sh tests/ast/build-probe.sh "$tmp/probe" --nominal
    python3 -B tests/ast/hbref.py "$tmp/projeto" main.prg cotar.prg desconto.prg politica.prg validate.prg \
       --probe "$tmp/probe/bindings" \
       --function desconto.prg Desconto CalcularTaxa \
       --method Politica Limitar Conferir \
       --type domain.ch Percentual Porcentagem

O comando emite JSON com a prévia, os hashes dos arquivos originais e
itens para revisão. Só execute um --probe local confiável. Sem essa opção
o programa cria o analisador temporário. Para outro exemplo, na mesma sessão

    python3 -B tests/ast/hbref.py contrib/hbhttpd core.prg log.prg widgets.prg tests/eshop.prg \
       -Icontrib/hbssl --probe "$tmp/probe/bindings" \
       --function core.prg UHttpdNew NovoServidor --method UHttpdLog IsOpen EstaAberto

Cada operação usa a versão original. O planejador agrupa intervalos físicos,
detecta sobreposição, calcula deslocamentos após todas as substituições e
compila uma cópia. Refaz as buscas pelos novos nomes, exigindo exatamente
os intervalos previstos. A prévia é experimental. Não aplique o patch
automaticamente. O diff é para leitura em UTF-8 e exibe escapes para bytes
inválidos. Não resolve outros perfis, consumidores externos nem despacho
dinâmico arbitrário. Os cabeçalhos que receberão edições precisam estar
na raiz do projeto ou abaixo dela. A prévia reconstrói as análises com os
fontes atuais. Ainda não aproveita o índice persistente da etapa 63.

A regra de nominal.ch permite declarar um identificador estável para Break

    DECLARE TYPE Percentual AS NUMERIC REQUIRE RANGE 0 TO 100 ERROR ID Percentual

O identificador final vira texto e permanece intacto ao renomear o tipo.
É uma regra experimental de pré-processamento. A forma antiga conserva
o comportamento anterior. Com VALIDAR, a prévia sinaliza break-value-changes
quando o tipo não tem identificador explícito. A escolha do identificador
cabe ao autor da API. O analisador não impõe unicidade entre domínios.

Execute python3 -B tests/ast/check_integrated.py para repetir as duas
variantes, os controles negativos e o exemplo hbhttpd. Em cinco PRGs
foram 21 pontos em sete arquivos. Com ERROR ID a saída permaneceu igual
em -gc0 e -gc3. Sem ele, quatro mensagens de erro mudaram. Na hbhttpd
foram quatro pontos em três arquivos, incluindo a chamada em tests/eshop.prg.
O teste recompila a biblioteca em cópias, regenera o HBX e compara seus
nomes exportados. Não inicia o servidor. As exportações e os diagnósticos
do verificador de contratos continuam visíveis para revisão.

### 65 — Prévia com índice, variáveis locais e parâmetros

Em Bash, a partir da raiz do clone compilado em Linux/GCC

    tmp=$(mktemp -d)
    sh tests/ast/build-probe.sh "$tmp" --nominal
    inputs=( tests/ast/symbols main.prg public.prg store.prg class.prg )
    python3 -B tests/ast/reopen.py "$tmp/symbols.sqlite" "${inputs[@]}" --probe "$tmp/bindings" --update
    python3 -B tests/ast/hbref.py "${inputs[@]}" --index "$tmp/symbols.sqlite" --probe "$tmp/bindings" \
       --local main.prg Main n quantidade \
       --parameter public.prg Dobrar n valor \
       --function public.prg Dobrar Duplicar

O índice deve ser local e confiável, gerado pelo mesmo analisador. A prévia
abre uma transação de leitura, valida a configuração e as entradas da seção
62 e rejeita uma geração desatualizada. Para atualizar, repita o comando
com --update. A prévia restaura todas as unidades originais do banco. Na
cópia candidata, reaproveita as ASTs sem dependências alteradas, ajustando
as origens relativas dos cabeçalhos externos. candidateModules lista as
unidades compiladas na verificação conjunta final. As verificações isoladas
de funções e variáveis podem executar compilações adicionais.

Use o nome da rotina original, mesmo quando a rotina também será renomeada.
Para uma implementação separada de método use o nome gerado, por exemplo
--parameter politica.prg Politica_Limitar n valorTaxa. A identidade lexical
vem dos eventos do compilador, incluindo o slot e a captura. O parâmetro
formal de uma implementação não inclui o rótulo da assinatura DECLARE.
Não há operação independente para parâmetros internos de blocos. A ferramenta
recusa origens compartilhadas e exige HRBs idênticos para o conjunto de edições
lexicais isolado. Isso não prova equivalência para referências dinâmicas.

    python3 -B tests/ast/check_indexed_preview.py
    python3 -B tests/ast/check_integrated.py
    python3 -B tests/ast/check_reopen.py
    python3 -B tests/ast/check_symbols.py

O primeiro teste compara as prévias com e sem SQLite, inclusive patches,
origens e revisões. A captura de n por um bloco acompanha a variável externa,
enquanto um bloco vizinho com parâmetro n permanece intacto. O controle
negativo tenta fazer a captura passar a usar um parâmetro do bloco.
Alterações posteriores em .prg ou .ch invalidam a prévia antiga.

Em uma execução local, sem inicialização do Python nem criação do banco,
a prévia lexical levou 52 ms sem índice e 18 ms com índice. O exemplo
com seis operações em cinco PRGs levou 154 e 101 ms, com 27 pontos em
sete arquivos. Ambos foram executados nas cópias com -gc0 e -gc3.
A prévia em IPAddr2Num da hbhttpd levou 1374 e 723 ms para nove pontos.
Só core.prg precisou ser recompilado na cópia. O servidor não foi iniciado.
Os tempos individuais não constituem garantia de latência.

### 66 — Records, unions, variantes e campos em MATCH

Na raiz do clone compilado em Linux/GCC, com Bash

    tmp=$(mktemp -d)
    sh tests/ast/build-probe.sh "$tmp" --nominal
    pp=tests/ast/ppmatch
    inputs=( "$pp/compostos" main.prg descrever.prg "-I$pp" )
    python3 -B tests/ast/reopen.py "$tmp/tipos.sqlite" "${inputs[@]}" --update --probe "$tmp/bindings"
    python3 -B tests/ast/hbref.py "${inputs[@]}" --index "$tmp/tipos.sqlite" --probe "$tmp/bindings" \
       --variant Situacao Ativo Vigente \
       --record dominio.ch Cliente Pessoa \
       --field Cliente nome apelido \
       --union dominio.ch Situacao Estado \
       --field Situacao.Ativo pessoa titular

O ponto em Situacao.Ativo qualifica o dono do campo na CLI. O código Harbour
continua usando a sintaxe original. Recompile o analisador e atualize o banco
após a mudança no formato das unidades. A prévia não grava os fontes.

O PP instrumentado registra as origens dos identificadores consumidos por
RECORD, PM_VARIANT e PM_CTOR. A regra efetivamente selecionada fornece o
vínculo entre a declaração e os literais consumidos em NOVO, PM_ARM,
PM_VARIANTS, PM_KNOWN, PM_UNARY, PM_RECORD e CAMPO. Isso inclui regras
geradas cujo resultado é vazio. Os nomes de cabeçalho e regras são os
dos protótipos registro.ch, match.ch e composto.ch. Outras implementações
de sintaxe e perfis de compilação não estão cobertos.

    python3 -B tests/ast/check_adt.py

A composição aninhada altera 19 posições em três arquivos, inclusive
CONTEM, RAMO e CAMPO. O ensaio homônimo altera três posições de
Entrega.Cancelada e preserva Reserva.Cancelada. A etiqueta observada passa
a Entrega.Devolvida. A prévia sinaliza mudanças de etiqueta ou chave
porque strings, dados persistidos e clientes externos podem usar o nome
anterior. Não há migração de dados. Dois acessos por chave literal nome
sobreviveram em main.prg e foram relatados sem edição. O aviso procura
índices literais restantes, pode incluir outros tipos e não cobre chaves
calculadas. Um campo ligado por alias posicional não renomeia o alias.

Na cópia de projeto/loja.hbp, o teste reproduz PM_EXPLICIT_FIELDS no
cabeçalho, pois a ferramenta ainda recebe uma lista explícita de PRGs.
Aprovado vira Aceito em dominio.ch, fabrica.prg, texto.prg e total.prg.
Acrescentar Pendente à union provoca erro em cada um dos dois consumidores
antes de incluir o novo ramo. O caminho corrigido imprime Pedido 42 120
aguardando 0 em -gc0 e -gc3. A comparação inclui prévias com e sem SQLite.

### 67 — Nomes persistidos independentes da refatoração

O protótipo opcional storage.ch usa regras do PP para substituir os nomes
de armazenamento por literais. Em um .ch compartilhado, inclua storage.ch,
declare os tipos, depois os mapeamentos e só então CONTEM e os usos.
Um trecho após a renomeação de Cliente e nome pode ser escrito assim

    RECORD Pessoa( apelido, idade )
    STORAGE Pessoa AS Cliente
    STORAGE Pessoa apelido AS nome

O construtor continua emitindo a etiqueta "Cliente" e a chave "nome".
Para uma union, qualifique variantes e campos com os nomes do fonte

    UNION Estado = Vigente( titular ), Inativo
    STORAGE Estado AS Situacao
    STORAGE Estado Vigente AS Ativo
    STORAGE Estado Vigente titular AS pessoa
    STORAGE Estado Inativo AS Suspenso

A etiqueta da primeira variante será "Situacao.Ativo". O lado direito
é um identificador convertido em texto com a grafia declarada. O lado
esquerdo acompanha a refatoração. Campos sem mapeamento continuam usando
seus nomes de origem. Ao adotar o recurso, reproduza os identificadores
já persistidos, incluindo maiúsculas e minúsculas. A ferramenta não conhece
os bytes de bases históricas. A ordem das regras do PP importa.

O PP acusa mapeamentos repetidos, colisões explícitas no mesmo escopo e
a chave reservada tipo. A instrumentação de hbref verifica ainda caminhos
desconhecidos, colisões com nomes implícitos e divergências entre unidades
que veem a mesma declaração. Essas últimas verificações exigem o analisador.
A prévia compara HRBs antes e depois das trocas mapeadas, isolando-as de
outras operações que possam alterar o código. storageVerified contém os
índices das operações verificadas, a partir de zero. A prova limita-se aos
módulos e ao perfil informados. Não abrange mudanças de formato, ordem de
campos, dados externos desconhecidos ou outras versões da serialização.

Para reproduzir em Linux/GCC, na raiz do clone com o histórico da etapa 66

    python3 -B tests/ast/check_storage.py --legacy
    python3 -B tests/ast/check_adt.py
    python3 -B tests/ast/check_indexed_preview.py
    python3 -B tests/ast/check_integrated.py

Sem --legacy o controle usa os cabeçalhos atuais sem STORAGE. Com a opção,
git show recupera os cabeçalhos do commit 04c03d0. A amostra reúne main.prg
e fabrica.prg de ppmatch/storage e descrever.prg de ppmatch/compostos.
Oito renomeações atingiram 39 pontos em três arquivos. Os dois executáveis
leram os dados um do outro usando hb_Deserialize. Novas gravações e leituras
seguidas de hb_Serialize produziram os mesmos 205 bytes em -gc0 e -gc3.
O controle escopos.prg usa dois tipos com variantes homônimas, um record
de um campo e uma variante de três campos. O PPO contém as chaves literais,
sem consulta de mapeamento em execução.

### 68 — RECORD compacto e gravação recuperável

No protótipo storage.ch a declaração abaixo fixa os nomes persistidos do
record e do primeiro campo. O segundo campo conserva o comportamento padrão.

    RECORD Pessoa AS Cliente( apelido AS nome, idade )

O PP consome um campo por vez. O marcador de cauda inclui o parêntese
de fechamento, exigido nas duas regras terminais. Os nomes após AS ficam
fora da renomeação. Para unions e variantes continue usando STORAGE.
O ensaio de 32 campos alternados entre explícitos e implícitos preservou
as chaves k1, f2, k31 e f32. A sintaxe é experimental e opcional.

O modo padrão de hbref.py continua produzindo uma prévia. Exemplo isolado
em Bash, Linux/GCC, na raiz do clone compilado

    tmp=$(mktemp -d)
    cp -r tests/ast/symbols "$tmp/projeto"
    sh tests/ast/build-probe.sh "$tmp" --nominal
    args=( "$tmp/projeto" main.prg public.prg store.prg class.prg --probe "$tmp/bindings" --local main.prg Main n quantidade )
    python3 -B tests/ast/hbref.py "${args[@]}" > "$tmp/plano.json"
    cat "$tmp/plano.json"
    id=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["planId"])' "$tmp/plano.json")

Após revisar o patch e os itens de review, aplique o plano e, se desejar,
reverta com o mesmo identificador

    python3 -B tests/ast/hbref.py "${args[@]}" --apply "$id"
    python3 -B tests/ast/hbref.py "$tmp/projeto" --undo "$id"

A aplicação refaz a prévia e compara o identificador que cobre a raiz,
operações, entradas de compilação, revisões e hashes dos bytes antes e
depois. O identificador detecta divergências, não autentica o usuário.
Só use projetos e ferramentas de confiança. A ferramenta grava os PRGs
e CHs listados. Regenerar HBX, atualizar índices e verificar consumidores
externos continuam sendo operações separadas.

O diretório privado .hbref/<planId> retém originais e manifesto. Não o
publique. Uma marca .hbref/pending indica gravação interrompida. Execute
--undo com o identificador indicado. O undo valida os originais e todas
as versões atuais antes de restaurar. Uma edição independente exige revisão
manual. Os backups permanecem disponíveis após o undo. Reserve esse
diretório para o experimento e exclua-o do controle de versão do projeto.

A substituição é atômica por arquivo. Outros leitores podem ver o projeto
em estado intermediário. O bloqueio cooperativo protege instâncias deste
gravador. Use sem editores ou compiladores concorrentes. O modo de acesso
rwx é preservado, mas não há garantia sobre proprietário, ACL ou atributos
estendidos. Links e arquivos com múltiplos nomes físicos são recusados.

    python3 -B tests/ast/check_recovery.py

O teste compara saída e bytes serializados, altera uma dependência que
não constava do patch, preserva uma edição posterior e força falha de
escrita e saída abrupta após o primeiro arquivo. O rollback ordinário
é automático. A recuperação após morte do processo usa --undo, sem probe.

### 69 — Usar o projeto do hbmk2 na busca e na refatoração

No Linux/GCC, com harbour e hbmk2 construídos neste checkout, execute
na raiz do repositório. Mantenha o índice e o probe fora do projeto
analisado e dos diretórios de inclusão.

    tmp=$(mktemp -d)
    sh tests/ast/build-probe.sh "$tmp" --nominal
    loja=tests/ast/ppmatch/projeto/loja.hbp
    hbref_loja() {
        python3 -B tests/ast/hbref.py "$loja" --probe "$tmp/bindings" --index "$tmp/loja.sqlite" "$@"
    }
    hbref_loja --profile
    hbref_loja --update
    hbref_loja --references Emitir
    hbref_loja --function src/fabrica.prg Emitir CriarPedido --variant Situacao Aprovado Aceito

A busca direta cobre rotinas. Use --module com o caminho relativo do
módulo que define a rotina para distinguir homônimos. Para gravar,
repita a prévia com --apply seguido do planId recebido. Para restaurar,
use hbref_loja --undo seguido do mesmo identificador. Atualize o índice
após cada mudança. O undo dispensa a resolução do projeto pelo hbmk2.

Use apenas projetos confiáveis. A descoberta chama hbmk2 com -traceonly
e -rebuild para obter a linha de compilação mesmo num projeto atualizado.
O hbmk2 ainda pode executar plugins ou tentar copiar arquivos de instalação,
como observado em hbxlsxml. Use uma cópia isolada para experimentos.

O perfil vale para o ambiente atual e uma única invocação de harbour.
Registra os PRGs em ordem, diretórios de inclusão, opções como -n, -w,
-es e -d, cabeçalhos forçados por -u+ e arquivos HBX. Múltiplas invocações,
PRGs externos à raiz e opções desconhecidas ficam fora deste protótipo.
A análise não cobre C nem configurações inativas. Uma mudança efetiva de
opções em um HBM invalida o índice mesmo com todos os PRGs intactos.

    python3 -B tests/ast/check_hbp.py

O teste reproduz as opções da linha original com o compilador comum
em modo HRB e compara os bytes por módulo com o índice. Abrange loja,
hbtip, hbhttpd, hbxlsxml, uhttpd e xhb. Só a cópia da loja passa também
por edição, build nativo, execução, reindexação e restauração.

Em contrib/xhb/hblog.prg, LOCAL PARAM mostra por que a AST precisa do
resultado da produção IdentName. O lexer reconhece PARAMETERS e o parser
devolve PARAM como identificador. O probe registra o nome resolvido
e mantém a origem nos cinco bytes da declaração.

### 70 — Quem decide a forma do FOR EACH

O compilador já conhece os símbolos. Em src/compiler/hbmain.c,
hb_compFunctionAdd e hb_compVariableAdd registram rotinas e variáveis.
A árvore de expressões tem outra duração. Em src/compiler/hbcomp.c,
hb_compExprNew cria um HB_EXPR e hb_compExprFree apaga seus componentes
e libera o nó. A limpeza da lista restante em hb_comp_free é reservada
a erros. Ao terminar uma compilação normal já perdemos essas expressões.

Há perda de informação até antes da liberação. Em include/hbexpra.c,
hb_compExprGenPush reduz antes de emitir p-code. hb_compExprGenStatement
pode mudar HB_EO_EQUAL para HB_EO_ASSIGN no próprio nó. Para refatorar,
é preciso guardar a forma escrita e ligar a ela a decisão semântica.
Convém testar o sinal de igualdade em atribuições e comparações como
próximo caso, incluindo ambos os usos numa expansão de .ch.

Em src/compiler/harbour.y, ForEach reduz as listas antes de chamar
hb_compEnumStart e as libera no fechamento do laço. A ação final agora
identifica ForList, ForArgs, Descend e ForStatements por nome. No build
HB_COMP_BINDING_TEST, HB_COMP_AST_FOREACH envia as posições dos filhos
na redução atual e o valor de direção usado na geração do laço.
O endereço de cada membro da união serve apenas para calcular a posição.
Nenhum ponteiro de expressão é armazenado ou enviado ao leitor.

O leitor usa os filhos já capturados. Não precisa saber quantas ações
intermediárias há na produção. Falha se o registro faltar ou os papéis
forem incompatíveis. Recompile o probe antes de atualizar o índice.
O teste de árvores inclui laços aninhados, duas coleções, corpo vazio,
NEXT com identificador, END e uma simulação de reordenação da produção.

    tmp=$(mktemp -d)
    sh tests/ast/build-probe.sh "$tmp"
    python3 -B tests/ast/trees.py "$tmp" "$PWD/bin/linux/gcc"
    python3 -B tests/ast/check_hbp.py

Nesta rodada, os leitores anterior (47de5c1) e atual receberam o mesmo
fluxo instrumentado. As 74 árvores completas coincidiram, com 145 laços.
Os 74 HRBs coincidiram com os do compilador comum. O objeto do parser
sem instrumentação, compilado com GCC -O2, foi idêntico antes e depois.

Limites do experimento. O leitor ainda monta o nó, conhece os tipos dos
filhos e interpreta ForStatements e outras produções. O adaptador ainda
depende de yyvsp, yylen e dos pontos de instrumentação do Bison. Este
ambiente não tinha Bison. O espelho harbour.yyc foi atualizado à mão
e compilado nos dois modos. Falta regenerá-lo a partir da gramática
com a versão compatível e verificar a equivalência antes de ampliar
o protocolo. Evitar uma série de adaptadores específicos por produção.

### 71 — Observadores escritos em Harbour e árvores emitidas pelo compilador

O compilador é a autoridade sobre sintaxe, significado das operações,
vínculos e proveniência. Uma extensão pode definir uma política de negócio
sobre esses fatos. Não deve precisar conhecer o texto de harbour.y, o
esqueleto do Bison ou a forma de uma expansão para reconstruir a linguagem.
Um comando criado pelo usuário continua sendo uma regra do PP, mesmo que
seu nome pareça uma palavra reservada.

O hbmk2 já tem plugins de build. O PP já tem callbacks e o compilador
tem saídas de diagnóstico. Este experimento acrescenta um fluxo separado
para observar expressões. A extensão roda em outro processo, em Harbour,
após o sucesso da compilação. Ela recebe dados próprios, sem ponteiros do
compilador. Pode contar usos, produzir diagnósticos ou mostrar a origem
de uma operação. O callback não participa da geração de p-code.

#### Reprodução

Na raiz de um checkout Linux/GCC já construído, use um diretório privado.
O arquivo de eventos contém nomes, caminhos e conteúdo de literais.

    python3 -B tests/ast/check_hooks.py

Para rodar somente o exemplo, com o diretório bin/linux/gcc no PATH,
execute o bloco em um shell com saída em caso de erro.

    set -e
    tmp=$(mktemp -d)
    sh tests/ast/build-probe.sh "$tmp" --hooks
    hbmk2 tests/ast/hooks/audit.hbp -o"$tmp/audit" -quiet -q0
    "$tmp/bindings" "$tmp/orders.jsonl" tests/ast/hooks/orders.prg -iinclude -n -gh -q0 -o"$tmp/orders.hrb" 2>"$tmp/orders.log"
    "$tmp/audit" "$tmp/orders.jsonl"

O primeiro argumento do compilador experimental é um arquivo novo.
A API de consumo no exemplo é OnExpression( cPath, bObserver ).
O bloco recebe a árvore, as origens e as expansões. O consumidor espera
um fluxo confiável de versão 1 encerrado por commit e só então chama o
bloco. O processo hospedeiro também deve verificar a saída do compilador.
O exemplo carrega tudo em memória e compartilha os mapas entre callbacks.
Para IDEs, medir consumo e latência antes de escolher o transporte final.

#### Origem e semântica

No exemplo, SAVE em orders.prg expande para IF e uma atribuição.
Os dois sinais de igualdade vêm de business.ch. O primeiro é EQUAL,
o segundo ASSIGN. Os operadores de multiplicação e soma vieram do
argumento escrito no PRG. Todos participaram da mesma expansão.
Assim, ter passado pelo PP não indica por si só o local a editar.

Cada registro source identifica arquivo, linha começando em 1, coluna
em bytes começando em 0 e comprimento. Zero como identificador indica
ausência de origem física conhecida. O registro expand distingue a regra,
o uso imediato, a expansão pai e a chamada externa. Em payments.prg,
PAY na linha 5 produz SAVE a partir da linha 2, que por sua vez usa
business.ch. O diagnóstico cita a linha 5. A cadeia segue o primeiro
token do padrão aplicado. Ainda não representa todas as contribuições
de concatenações ou transformações com várias origens.

A gramática marca o operador antes de hb_compExprSetOperand reorganizar
a árvore. O compilador percorre HB_EXPR ao gerar um valor ou comando,
antes da redução local, após a decisão de atribuição em contexto de
comando. Não se preservam necessariamente simplificações anteriores.
O caminho --hooks compila harbour.yyc diretamente. Não executa
parser_probe.py nem syntax_tree.py. A gramática e o arquivo gerado
foram sincronizados manualmente neste ambiente sem Bison. A regeneração
com a versão compatível segue pendente.

#### Limites e medidas

O fluxo experimental cobre raízes binárias nesses dois pontos, inclusive
em listas. Não é a AST inteira do módulo. Valores sem representação ou
além do limite de profundidade aparecem como opaque. Um envio tem
receptor, seletor e argumentos, sem afirmar que a classe foi resolvida.
O build de teste usa um processo por fluxo e um FILE global. Antes de
integrar compilação embutida ou concorrente, mover o destino para o
contexto de cada compilação. O índice hbref existente ainda usa a árvore
reconstruída em Python. O novo fluxo é independente dele.

Nos seis projetos, 74 HRBs iguais aos do compilador comum. Dos 8.538
eventos de expressão, 1.561 continham ao menos um nó opaque. A contagem
não mede cobertura de todas as construções do Harbour. Sete objetos
do caminho normal compilados com GCC -O2 foram idênticos aos anteriores.

Para migrar o índice, publicar também os vínculos decididos pelo
compilador, os blocos, declarações e operações ausentes. Comparar as
consultas nos projetos reais. A extensão deve poder indicar que um fato
não está disponível sem recorrer a uma interpretação paralela do PRG.

### 72 — Política de atribuição e custo de extensão

O [ensaio de diagnósticos](lint-cost.md) compara decisão direta, módulo C,
callback Harbour e processo persistente. Os quatro perderam o mesmo FOR
até a correção no parser. Preservar esse teste como verificação independente
da cobertura. A desigualdade não exata de strings foi reproduzida e ficou
no [backlog D1.1](diagnostics-agents.md). Retomar a emissão nativa de fatos
e vínculos antes de promover os observadores a API pública.

### 73 — A política de comparação pertence à aplicação

O piloto restringe as comparações de igualdade e desigualdade pela
origem física do operador após a expansão. A chamada de uma função
externa não transfere a política ao corpo dela. Em um comando importado
o PP pode combinar um operador da biblioteca com outro fornecido como
argumento pelo programador. Cada um conserva sua própria origem.
A decisão é tomada pelo compilador ao criar a expressão de comparação.

O executável de teste Linux aceita uma lista explícita de caminhos
no início da linha de comando. Os caminhos são resolvidos com realpath.
Para incluir um CH próprio, listá-lo também. O ensaio não infere autoria
por extensão de arquivo, pasta ou nome da função.

    python3 -B tests/ast/check_comparisons.py
    d=$(mktemp -d)
    sh tests/ast/build-probe.sh "$d" --compare
    cd tests/ast/comparisons
    "$d/bindings" --own=mixed.prg --own=business.ch mixed.prg -n -gh -ke1 -o"$d/mixed.hrb"

As opções são exclusivas deste build experimental. O nível -ke0 deixa
a regra desligada, -ke1 gera W0038 e -ke2 gera E0083. A severidade geral
-es2 pode impedir a geração do alvo mesmo no modo de aviso. O piloto
inclui = em comparação, ==, !=, <> e #. Atribuição por = fica na
investigação D1. A política cobre qualquer tipo de operando e permite
qualquer função. Não garante que uma função escolhida tenha a semântica
desejada. Também não cobre fontes virtuais ou operadores sem uma posição
física conhecida. Não há correção automática.

Em mixed.prg a aplicação forneceu uma comparação como argumento de
LIB_TEST. A inclusão da biblioteca gerou outra comparação. O teste exigiu
o aviso na primeira e a ausência de aviso na segunda. Com apenas o PRG
selecionado houve seis avisos. Com o CH próprio houve sete. O controle
que seleciona deliberadamente vendor/api.ch falhou com E0083 no CH.

A aplicação main.prg compilada com -ke2 foi ligada com uma biblioteca
estática compilada separadamente e compare.prg fora da política.
A biblioteca permaneceu idêntica. IgualExato e DiferenteExato encapsulam
a operação exata. Para strings, hb_LeftEq já implementa a comparação de
prefixo usando a página de código ativa. O exemplo teve o mesmo resultado
com SET EXACT ligado e desligado, inclusive com prefixo vazio, inversão
dos argumentos e espaço final. Os exemplos não incluem validação de
tipo. Para uma API específica de texto, definir o contrato dos operandos.

O PP testa comandos no começo de uma instrução lógica. Uma regra
#xtranslate pode ser usada dentro de expressão. A função oferece nome,
chamada e parâmetros normais sem outra expansão. Preferir funções na
API pública e usar traduções apenas quando houver ganho demonstrável.

No teste de escala, tratamos os PRGs de cada projeto como se fossem da
aplicação, sem selecionar seus CHs. Foram 1.651 avisos em 74 PRGs,
com HRBs idênticos ao controle e -es0 nos dois lados. A quantidade mede
o alcance da restrição ampla. Não constitui evidência de 1.651 erros.
Investigar configurações independentes para igualdade exata, comparações
dependentes de SET EXACT e atribuição. Considerar um manifesto de fontes
gerenciado pelo hbmk2 antes de promover a experiência a recurso estável.

### 74 — Três políticas de operadores no código da aplicação

O piloto da seção 73 agora separa as três decisões. Cada nível pode
ser 0 (desligado, padrão), 1 (aviso) ou 2 (erro). Os nomes das opções
continuam experimentais, exclusivos do build --compare.

| Opção | O que aciona a regra | Aviso | Erro |
|---|---|---|---|
| -ka | Atribuição escrita com =, inclusive em FOR | W0040 | E0085 |
| -kl | Comparação com =, !=, <> ou # | W0038 | E0083 |
| -kq | Igualdade exata com == | W0039 | E0084 |

-ke continua ajustando as duas regras de comparação de uma vez.
A última configuração de cada regra prevalece. Por exemplo, -ke1 -kq0
avisa sobre a igualdade comum e suas negações, permitindo a igualdade
exata. No piloto anterior, a igualdade exata também usava W0038/E0083.
Agora tem códigos próprios. O nível geral -es2 continua afetando avisos.

    python3 -B tests/ast/check_comparisons.py
    d=$(mktemp -d)
    sh tests/ast/build-probe.sh "$d" --compare
    cd tests/ast/comparisons
    "$d/bindings" --own=operators.prg --own=business.ch operators.prg -n -gh -ka1 -kl1 -kq0 -o"$d/operators.hrb"

Em operators.prg, na expressão `result = a = b`, a atribuição está na
coluna 11 e a comparação na coluna 15, em bytes, começando por 1.
O parser resolve os papéis. O PP identifica o arquivo proprietário do
operador. O teste inclui uma escrita definida em business.ch e uma
comparação em vendor/api.ch dentro da mesma instrução. Apenas a primeira
entrou no escopo selecionado.

O teste percorre as 27 combinações, verifica a geração ou supressão do
HRB, os códigos de diagnóstico e o efeito de opções sobrepostas. A
aplicação main.prg foi compilada com as três regras em erro. O módulo
compare.prg também foi selecionado, com -ka2 -kl2 -kq0 para que possa
implementar a igualdade exata. A biblioteca de terceiros foi ligada
separadamente e permaneceu intacta.

Foram 646 avisos de igualdade comum ou desigualdade, 1.005 de igualdade
exata e zero de atribuição com = nos 74 PRGs selecionados. A contagem
inclui qualquer tipo de operando. Não indica a quantidade de comparações
parciais de strings realmente executadas. Os HRBs permaneceram iguais
ao controle. O hbtest recompilado com as três políticas em aviso e -es0
passou nas 5.033 verificações. Ainda falta validar a regeneração com Bison.
A próxima etapa da AST é disponibilizar o vínculo semântico junto da
origem da expressão para consumidores do projeto.

### 75 — Identidade de variáveis emitida pelo compilador

O experimento --hooks emite JSONL v2. hb_compVariableAdd associa um
symbol à declaração de local, parâmetro, variável de bloco ou estática.
hb_compVariableFind registra consultas associadas a expressões. O campo
node permite cruzar uma consulta com a folha de variável quando publicada.
Os identificadores só valem dentro daquele fluxo. symbol zero indica que
a consulta não recebeu vínculo. O slot de uma estática pode ser relativo
à função na declaração e absoluto no uso. Uma captura pode ter slot
negativo. Em ambos os casos a identidade é a da declaração original.

Em tests/ast/hooks/scopes.prg, PREPARE declara duas variáveis distintas
a partir do mesmo token em scopes.ch. A consulta por symbol da primeira
encontra seis eventos, incluindo a inicialização, duas capturas e o uso
preservado antes da otimização de BUMP. Os parâmetros homônimos dos dois
blocos têm identidades próprias. Uma edição física em scopes.ch afetaria
também a segunda função. Antes de renomear é preciso agrupar por origem
e conferir todas as expansões atingidas, inclusive em outros módulos.

OnBinding chama o observador Harbour após validar o fluxo concluído.
lookup.prg mostra a consulta por symbol. OnExpression ainda lê v1.
A contagem de consultas inclui inicializações e pode repetir ocorrências.
Não mede o número de edições. Não há interpretação da sintaxe pelo hook.

Reprodução em Linux/GCC com python3 -B tests/ast/check_hooks.py.
Nos seis projetos foram 74 HRBs idênticos ao controle, 29.152 consultas
vinculadas e 284 sem vínculo, todas HB_VS_GLOBAL_MEMVAR. Das 8.538
expressões publicadas, 1.561 ainda contêm nós opacos. O hbtest gerado
com a instrumentação passou em 5.033 verificações. O parser versionado
foi sincronizado manualmente com harbour.y. Falta regenerar com Bison.
A próxima prova é ligar funções entre módulos preservando a distinção
entre funções públicas e estáticas homônimas.

### 76 — Um token do cabeçalho, três destinos de chamada

Em tests/ast/hooks/project, dispatch.ch contém a regra

    #xcommand SHARED CALL => OutStd( Price() )

Em app.prg a expansão alcança a função pública de service.prg.
Em leftside.prg e rightside.prg alcança duas funções STATIC, ambas
declaradas depois do uso. Os três usos têm o mesmo arquivo, linha e
coluna na definição da regra. A outra regra, DISPATCH <target>, conserva
a origem do argumento escrito no PRG. O exemplo inclui DO Finish e
@Price(). O endereço de função aparece como address. O destino de
Eval(p) em execução continua fora do alcance desta análise.

Contraprova em diretório temporário com python3 -B tests/ast/check_hooks.py.
O teste usa as posições emitidas pelo compilador (linhas a partir de 1,
colunas em bytes a partir de 0) para trocar Price por QuotePrice na
declaração pública, na tomada de endereço e no cabeçalho. A aplicação
recompila e a saída muda de LLRRP!P para PLPRP!P. As duas chamadas
expandidas nos módulos laterais agora alcançam a função pública.
As duas chamadas diretas continuam locais.

O fluxo experimental v3 registra routineUse durante a geração de pcode
e routine com a tabela final do compilador. A chave é o módulo mais a
posição do símbolo, válida nessa compilação. O consumidor routines.prg
recebe um fluxo concluído por PRG, na ordem do projeto, e cruza apenas
os símbolos emitidos. Preserva destinos estáticos, lista candidatas
públicas e expõe duplicatas como ambiguous. A vinculação efetiva de
bibliotecas e o carregamento dinâmico não foram simulados. A coleta
não cobre chamadas eliminadas antes da emissão nem todos os usos de
um token pelo PP. Não se deve interpretar ausência como prova de desuso.

Nas seis amostras anteriores, 1.263 usos estáticos, 618 com uma candidata
pública (179 entre módulos), 6.682 externos ao conjunto e 44 diferidos.
Os 74 HRBs permaneceram idênticos. O hbtest instrumentado passou nas
5.033 verificações. Parser sincronizado manualmente, Bison pendente.

Próxima prova para o planejador de edição: reunir os destinos por trecho
físico em todos os módulos, mostrar as expansões afetadas e comparar os
vínculos antes e depois em cópia. Neste exemplo uma saída manual é passar
o nome explicitamente pela regra DISPATCH nos pontos de uso.

### 77 — Backlog de isolamento de variáveis PUBLIC e PRIVATE

Para aplicações que optarem pela política, tratar a criação de variáveis
PUBLIC e PRIVATE como prática a isolar em módulos de adaptação. A permissão
deve ser explícita no próprio PRG, antes do primeiro token de código, sem
propagação por cabeçalhos ou para o próximo PRG. A interface do adaptador
pode expor funções públicas comuns. A restrição é sobre variáveis.

Prova de referência no compilador deste fork com harbour -n -kp -q0 -gh.
Cada linha abaixo foi compilada separadamente dentro de PROCEDURE Sample().

| Trecho | Resultado atual |
| --- | --- |
| PRIVATE x | E0080 |
| PUBLIC x | Compila |
| __mvPublic( "X" ) | Compila |
| m->x := 1 | Compila |
| MEMVAR x | Compila |
| PARAMETERS x | Compila |

Com PRIVATE x, #pragma ALLOWPRIVATE(ON) no início do PRG liberou o uso.
O mesmo pragma em permit.ch incluído na primeira linha gerou E0024 no
cabeçalho e E0080 no PRG. A gramática encaminha PUBLIC a __MVPUBLIC e
PRIVATE a __MVPRIVATE. O teste atual em hb_compGenPushFunCall só verifica
a segunda rotina.

Critérios para a próxima experiência:

- Manter a política desligada por padrão e oferecer aviso e bloqueio.
  Preservar o significado atual de -kp e de ALLOWPRIVATE. A permissão
  para PRIVATE não deve liberar PUBLIC implicitamente.
- Testar comandos, chamadas diretas e expansões de CH. Compilar dois PRGs
  juntos e separadamente, invertendo a ordem, para verificar o isolamento.
- Medir separadamente criação, escrita e leitura de memvars, inclusive
  PARAMETERS e acessos indiretos. Uma declaração MEMVAR por si só não
  identifica se o valor em execução é público ou privado. Investigar uma
  política de acesso para evitar que o estado escape do adaptador.
- Excluir os módulos autorizados da edição automática e manter as chamadas
  à fachada visíveis nas consultas do projeto. Aplicar a política aos
  módulos escolhidos pela aplicação, sem impor migração às dependências.

Esta anotação não implementa um novo flag. A prova de destinos por origem
da seção 76 continua como próxima tarefa da refatoração.

### 78 — Prévia de renomeação com verificação dos destinos observados

Em Linux/GCC com o Harbour construído, executar a partir da raiz

    python3 -B tests/ast/routine_preview.py tests/ast/hooks/project/example.hbp service.prg Price QuotePrice
    python3 -B tests/ast/routine_preview.py extras/httpsrv/uhttpd.hbp _cookie.prg uhttpd_CookieNew uhttpd_CreateCookie

O primeiro comando retorna shared-origin, os três destinos em dispatch.ch
e código de saída 1. O segundo retorna preview, duas edições em JSON e
código 0. site contém caminho, linha a partir de 1, coluna a partir de 0
e comprimento em bytes. As coordenadas se referem aos arquivos originais.
Nenhum dos comandos aplica a prévia ao projeto.

O compilador fornece posições e símbolos. routines.prg cruza destinos.
O planejador Python agrupa pelo trecho físico, verifica os bytes, simula
as edições em ordem inversa e recompila todos os módulos em cópia. Até
a descoberta do perfil do hbmk2 ocorre na cópia. Compara a sequência de
eventos de rotina com posições ajustadas e destinos identificados pelo
módulo, visibilidade e nome esperado. Também compara eventos de variáveis
com origem. Não interpreta a gramática do PRG ou as regras do PP.

Em check_hooks.py, quando os três usos de Price passam a apontar para
a mesma função, há cinco edições, uma delas no CH para três expansões.
O executável imprime PPPPP!P antes e depois. Outra tentativa usa o nome
de uma STATIC de outro módulo. A compilação passa, mas changed-bindings
impede a emissão de edições. O teste cobre também DO e o conflito da
seção 76 visto de cada uma das três declarações.

No servidor HTTP de quatro módulos a prévia cruzou 1.198 eventos de
rotina e propôs mudanças em _cookie.prg e _session.prg. Mediana de
616 ms em cinco execuções locais com as ferramentas já construídas
(587 a 661 ms). A CLI isolada também constrói as ferramentas. O servidor
não foi executado. Ainda não há cache incremental nesta prova.

Limites: projetos confiáveis autocontidos no perfil suportado, sem HBX
nem links simbólicos. Apenas nomes novos ASCII. A comparação não cobre
despacho em execução, consumidores externos, usos eliminados antes da
emissão ou todos os papéis de um token do PP. Preview não certifica
equivalência semântica. Próxima prova: um mesmo argumento do PP usado
como chamada e como texto ou seletor na mesma expansão.

### 79 — Uma chamada, um texto e um seletor com a mesma origem

Em tests/ast/hooks/roles, três PRGs e um CH reproduzem a falha.

    #xcommand REPORT <obj> USING <fn> => OutStd( <fn>(), <"fn">, <obj>:<fn>() )
    REPORT o USING Price

A conversão em texto é explícita na regra. O marcador <fn> captura o
argumento Price, <"fn"> pede sua representação textual e <obj>:<fn>()
reutiliza a captura como seletor. O PP cumpriu a diretiva exatamente
como escrita. A instrumentação apenas observa essa transformação, que
já existia. O erro estava na prévia v3, que propunha editar o argumento
no PRG e a declaração pública sem informar os outros efeitos da edição.
A diretiva no CH permaneceu intacta durante a contraprova.
O executável imprimia "function Price original". Na cópia com as duas
edições passou a imprimir "function QuotePrice redirected". Catalog
implementa ambos os métodos. Nenhum erro de compilação ou de execução
denuncia a troca. A função pública continua retornando o mesmo valor.

A prévia agora exige o fluxo experimental v4. O PP registra o papel text
quando serializa identificadores em texto, inclusive nos marcadores
<"fn">, #<fn> e <(fn)> quando este realmente converte o argumento.
A redução SendId registra selector para um identificador explícito.
Assim, até um seletor fora das raízes exportadas da árvore é observado.
O consumidor cruza essas ocorrências com o trecho que pretende editar.
Uma origem compartilhada gera shared-origin sem uma lista de edições.
Para reproduzir em Linux/GCC, na raiz do repositório, use

    python3 -B tests/ast/routine_preview.py tests/ast/hooks/roles/roles.hbp service.prg Price QuotePrice

O conflito esperado fica em app.prg, linha 4, coluna 18 em bytes a partir
de zero, comprimento 5. O código de saída esperado é 1. Em check_hooks.py
cada papel é testado isoladamente. Quando o CH usa <obj>:Price() escrito
literalmente e não transforma o argumento em texto, a renomeação do
argumento é permitida. A identidade física é diferente apesar do nome.

O evento text registra uma operação do PP. Uma expansão posterior pode
descartar o texto, portanto o diagnóstico é conservador. Não há prova
de resolução de seletores por macro nem cobertura de toda concatenação.
A política restringe esta prévia e não proíbe a construção no compilador.
Paridade em 74 HRBs nos seis projetos e 5.033 verificações do hbtest.
As ações de harbour.y e harbour.yyc foram sincronizadas manualmente.
Falta regenerar com Bison.

### 80 — Reanálise incremental dentro da prévia

O PP já comunica os arquivos abertos a hb_pp_fileIncluded. O fluxo
experimental v5 expõe cada entrada da lista como input, inclusive o PRG
e cabeçalhos sem tokens. O planejador guarda o SHA-256 do conteúdo das
entradas por módulo. A verificação da cópia editada recompila os módulos
com entradas alteradas e reaproveita os restantes. Uma mudança no perfil
ou no conjunto de arquivos da cópia invalida toda a sessão, pois um
arquivo novo pode mudar a resolução de um include. A consulta em Harbour
sempre cruza as rotinas do projeto inteiro. Uma definição pública pode
mudar o destino de chamadas em módulos cujo próprio texto não mudou.

A entrada reduzida do resolvedor contém os eventos originais de rotina,
uso e respectivas origens, com início e fim do fluxo. A prévia continua
comparando variáveis e papéis do PP. O compilador ainda produz o fluxo
completo. Nenhuma regra de sintaxe é interpretada no cache.

Em tests/ast/check_hooks.py, para quatro PRGs, foram recompilados zero
sem alteração, três ao alterar um CH transitivo inicialmente vazio, um
ao mudar somente service.prg preservando tamanho e data, três ao alterar
dispatch.ch e quatro ao criar um arquivo. Em cada passo os resultados
foram comparados aos da análise completa. Uma chamada em app.prg passou
a externa depois da mudança em service.prg sem recompilar app.prg.

Reprodução em Linux/GCC com python3 -B tests/ast/bench_routine_preview.py.
Prévia de uhttpd_CookieNew para uhttpd_CreateCookie no servidor HTTP,
oito execuções por configuração em ordem rotativa, mesma prévia nas 32.
Medianas locais em ms, incluindo cópia e análise inicial, sem construir
as ferramentas dentro do intervalo medido.

| Análise da cópia editada | Fluxo completo no resolvedor | Entrada reduzida |
| --- | ---: | ---: |
| Completa | 653 | 507 |
| Incremental | 530 | 380,5 |

O cache dura uma prévia. Não altera o hbmk2 e não é um índice persistente
de editor. Pressupõe cópia privada sem escritas concorrentes, ambiente,
ferramentas e caminhos de busca externos estáveis. O teste não cobre
mudanças de relógio em macros dependentes de tempo. O custo da primeira
análise permanece, assim como o de cruzar novamente os símbolos.

### 81 — Ordem entre pré-processamento e compilação

O PP prepara os tokens antes que o analisador sintático os consuma.
No caminho normal de compilação do PRG, o processamento é sob demanda.
O parser pode reduzir uma expressão anterior enquanto um include posterior
ainda nem foi aberto. O PPO é uma saída opcional desse fluxo.

```mermaid
sequenceDiagram
    participant C as Compilador
    participant P as Parser
    participant L as Léxico do compilador
    participant PP as Pré-processador
    C->>PP: hb_compInitPP e regras de base
    C->>PP: hb_pp_reset e hb_pp_inFile por módulo
    C->>P: hb_comp_yyparse
    loop Conforme o parser pede entrada
        P->>L: hb_comp_yylex
        L->>PP: hb_pp_tokenGet
        opt Sem tokens prontos
            PP->>PP: hb_pp_preprocessToken
            PP->>PP: Diretivas, includes e substituições
        end
        PP-->>L: Token pré-processado ou fim
        L-->>P: Símbolo da gramática
        P->>P: Reduções e ações do compilador
    end
    P-->>C: Fim da análise
    C->>C: Finalização e geração da saída
```

O desenho resume o percurso normal. O léxico pode consumir vários tokens
para devolver um símbolo e o parser pode antecipar a leitura. Também há
tokens internos do léxico. Não há equivalência de uma linha física para
uma redução. A opção de varredura que usa hb_compParserRun segue outro
caminho.

Referências no código do fork:

- src/compiler/hbmain.c inicia o PP, reinicia o contexto por módulo, abre
  a entrada e chama hb_comp_yyparse no caminho normal. src/compiler/ppcomp.c
  instala as regras de base e o callback hb_pp_fileIncluded.
- src/compiler/harbour.yyc associa yylex a hb_comp_yylex. Em
  src/compiler/complex.c essa função obtém tokens com hb_pp_tokenGet.
- src/pp/ppcore.c implementa hb_pp_tokenGet. Quando falta saída pronta,
  ele chama hb_pp_preprocessToken. Esta rotina lê a entrada, trata a pilha
  de includes e as diretivas, executa o ciclo de substituições e chama
  hb_pp_genLineTokens. A escrita opcional do PPO ocorre em hb_pp_tokenGet.
- doc/pp.txt contém notas históricas sobre a lógica e a compatibilidade
  com Clipper. doc/pp_prg.txt descreve a API de PP para programas Harbour.
  A ordem acima foi conferida no código do compilador.

Prova em tests/ast/check_hooks.py. Em order.prg, TARGET começa definido
como AlphaTarget. Depois da primeira chamada, switch.ch redefine TARGET
como BetaTarget. A sequência filtrada do fluxo v5 foi

1. Abertura de order.prg e expansão da primeira definição.
2. Registro da chamada ALPHATARGET em hb_compGenPushFunCall, logo antes
   da emissão de HB_P_PUSHFUNCSYM.
3. Abertura de switch.ch e expansão da segunda definição.
4. Registro da chamada BETATARGET.

O teste compara eventos e HRB com e sem -p e verifica as duas expansões
no PPO. As duas compilações produziram os mesmos eventos e bytes de HRB.

Consequência para o cache: a unidade de reprocessamento é o módulo desde
o início. Quando muda um CH, cada módulo dependente repete o fluxo inteiro,
com seu próprio estado de PP. Não se compila o CH isoladamente nem se
reaplica sua última definição às chamadas anteriores. A lista de entradas
só é reutilizada depois de concluída a compilação instrumentada.

### 82 — Sessão do índice e vida útil do estado do PP

Em src/pp/ppcore.c, hb_pp_setStdBase marca definições, traduções e
comandos de base. hb_pp_reset remove regras não padrão, limpa condições,
fecha arquivos e reinicia contadores. No protótipo cada PRG reanalisado
começa em um processo novo do compilador. Só os dados de módulos concluídos
e os vínculos do projeto ficam na memória da sessão.

Em Linux/GCC, a partir da raiz de um build pronto, executar

    python3 -B tests/ast/index_session.py extras/httpsrv/uhttpd.hbp

Enviar um objeto JSON por linha. A geração começa em 1 no primeiro refresh.

    {"op":"refresh"}
    {"op":"find","generation":1,"name":"uhttpd_CookieNew"}
    {"op":"preview","module":"_cookie.prg","old":"uhttpd_CookieNew","new":"uhttpd_CreateCookie"}
    {"op":"find","generation":2,"name":"uhttpd_CookieNew"}

Cada refresh bem-sucedido copia o projeto em área privada, consulta o
perfil, valida dependências, atualiza vínculos e publica uma nova geração.
Find consulta apenas a geração indicada e retorna todos os homônimos
com seus destinos. Não lê o disco. O cliente solicita refresh após editar.
Preview começa por um refresh. O campo rebuilt descreve essa atualização
e exclui as compilações da simulação. A prévia trabalha em uma ramificação
do cache. O índice publicado ainda descreve os nomes originais.
Se o refresh falhar, o cache anterior continua disponível para recuperação,
mas consultas ficam suspensas até a próxima atualização válida.
A sessão termina com o processo, sem persistência em disco.

tests/ast/check_session.py compara cada atualização com uma análise nova.
Dois PRGs incluem o mesmo CH. Uma definição local de A muda apenas seu
destino. O CH transitivo de B só invalida B. A opção -DPRIVATE_RULE muda
o perfil e desativa essa inclusão em ambos. Ao remover a opção o destino
anterior volta. Um erro proposital no último módulo testa o descarte da
atualização parcial. A prévia preserva o índice e os arquivos de origem.

Medições locais com o servidor HTTP de quatro PRGs e ferramentas prontas:
274 ms para a primeira atualização, medianas de 31,9 ms para seis
atualizações sem edição, 187,2 ms para seis prévias e 0,0034 ms para mil
consultas individuais ao nome acima. Os tempos de consulta incluem a
serialização em memória, excluem transporte e leitura do disco.
O teste separado da CLI verificou a rejeição de uma geração antiga.

Continuam valendo os limites da seção 80. A cópia deve ser estável durante
a atualização. Não há monitoramento de arquivos nem invalidação por
relógio para __DATE__, __TIME__ e __TIMESTAMP__. A sessão pressupõe
ambiente e caminhos externos estáveis e um projeto confiável autocontido.

### 83 — Estabilidade e invalidação

Em tests/ast/check_index_scale.py, 200 atualizações em 12 PRGs e três
CHs, com comparação completa a cada passo. Foram 160 edições de comentário
em um PRG e 40 mudanças de destino em regras compartilhadas. Mediana
incremental local de 16,15 ms. RSS do processo Python amostrado a cada
40 operações entre 16.788 e 17.000 KiB. O ensaio adicional do índice de
PRGs do XHB (42 módulos, sem editar exports HBX) levou 2.059 ms a frio e
158, 148 e 172 ms ao alterar um módulo por vez, acima da meta de 100 ms.
Nenhuma divergência observada. A amostra curta no XHB não prova que o
consumo de memória estabiliza nesse projeto.

O PP emite clock no fluxo v6 ao expandir __DATE__, __TIME__ ou __TIMESTAMP__.
Esses módulos voltam a ser processados a cada refresh. Mudanças no ambiente,
nos executáveis e no inventário dos diretórios explícitos de include
invalidam o cache. A hipótese continua sendo de projeto estável durante
cada operação. Não há sincronização de relógios entre processos.

### 84 — Expressões e estrutura do parser

Em tests/ast/check_native_syntax.py, o inventário encontra os 58 nomes
de HB_EXPR_OPERATOR no emissor. Essa verificação estática não demonstra
todos os caminhos em execução. Os pontos de emissão de push e statement
agora incluem raízes não binárias. No corpus de 74 PRGs foram 16.966
eventos de expressão e zero com nós opacos. O limite defensivo é 160
níveis. Reduções anteriores à emissão, corpos de blocos estendidos e
valores gerados em execução continuam exigindo interpretação cuidadosa.

O modo opcional --syntax do build-probe.sh gera uma cópia temporária do
parser versionado. O script native_syntax.py acrescenta observadores C às
operações de shift e reduce e falha se os pontos de inserção mudarem.
A árvore concreta de reduções é montada no compilador com os nomes e
tamanhos das regras do próprio Bison. É complementar à AST de expressões.
Não há análise de sintaxe em Python. Terminais de identificadores diretos
têm origem quando disponível. Os demais podem ter origem zero. A prova
verifica uma raiz única, declarações, FOR, IF, WHILE, DO CASE, SEQUENCE,
IIF, referências, blocos, alias e macro. Não foi gerado um grafo de
fluxo de execução. Bison continua ausente no ambiente. O modo --hooks
normal não paga o custo dos eventos syntax.

### 85 — Cobertura observada do parser

tests/ast/check_native_syntax.py também valida os 74 módulos dos seis
projetos. Em cada fluxo cada filho é consumido uma vez e resta uma única
raiz Main. Todos os HRBs coincidiram com o controle. Foram observadas 349
regras entre as 656 numeradas pelo Bison. O teste imprime as não observadas.
Essa contagem inclui regras internas e de tratamento de erros no denominador.
Não equivale à cobertura semântica da linguagem. Para avaliar deriva,
executar o teste novamente ao mudar a gramática ou o esqueleto do parser.

### 86 — Transações de renomeação em Linux/GCC

O ponto de entrada tests/ast/rename_transaction.py usa o compilador
instrumentado para resolver os vínculos e o Harbour de controle para
comparar os HRBs. No projeto confiável, a partir da raiz do fork,
o comando abaixo apenas gera a prévia e o diff.

    python3 -B tests/ast/rename_transaction.py tests/ast/hooks/project/example.hbp service.prg Finish FinishOrder

Para aplicar numa cópia de trabalho, repetir o comando com --apply e
o valor de revision. Para desfazer ou recuperar após interrupção, usar
o caminho do mesmo HBP e --undo seguido da revisão, sem os nomes.
O argumento --variable arquivo:linha:coluna seleciona a declaração de
variável no módulo indicado. Linha começa em 1, coluna em bytes começa
em 0. A declaração pode estar em CH. Mais de uma declaração no mesmo
trecho do módulo impede a edição por essa interface.

O modo de sessão com escrita é optativo. Exemplo de início

    python3 -B tests/ast/rename_transaction.py tests/ast/hooks/project/example.hbp --session

Enviar um objeto JSON por linha e usar a geração e a revisão retornadas.

    {"op":"plan","module":"service.prg","old":"Finish","new":"FinishOrder"}
    {"op":"apply","generation":1,"revision":"<revisão do plano>"}
    {"op":"undo","generation":2,"revision":"<revisão do plano>"}

Para variáveis, incluir em plan o campo variable com a lista de arquivo,
linha e coluna da declaração. O leitor index_session.py continua sem
aplicar edições. A sessão de escrita atualiza o índice depois de aplicar
e desfazer. Se a atualização falhar, ready fica falso e refreshError
identifica o problema. O estado da escrita vem em status.

Antes de escrever, a ferramenta reconstrói o plano e verifica sua revisão,
que inclui o conteúdo do projeto, dependências externas observadas, diff
e hashes dos HRBs resultantes. Para variáveis o HRB deve permanecer
idêntico. Para rotinas permite-se a troca de nome nas tabelas de rotinas
e símbolos nos módulos atingidos. O planejador também verifica destinos,
papéis compartilhados, locais, estáticas e parâmetros. A simulação ocorre
em cópia privada. Os perfis suportados são os da seção 78. Módulos que
expandem relógio não são aceitos para escrita.

A gravação usa bloqueio cooperativo do diretório, substituição atômica
por arquivo e registro de recuperação com os bytes originais no diretório
pai do projeto. O registro .harbour-undo-REVISAO.json contém código-fonte,
é privado e permanece até a reversão. Guardar a revisão e proteger esse
diretório. Desfazer transações sobrepostas na ordem inversa. Se algum
arquivo tiver outras edições, a recuperação se recusa a sobrescrevê-las.
A operação não é atômica para leitores externos do conjunto de arquivos.
Um editor que ignore o bloqueio ainda pode concorrer com a substituição.
Preservam-se bytes não editados e permissões de modo. Não há garantia de
preservar ACLs, atributos estendidos ou identidade de inode.

Em tests/ast/check_transactions.py, os testes usam apenas cópias.
Sete renomeações cobrem parâmetros, captura, parâmetro de bloco, estática,
função estática, procedimento via DO e função pública via endereço e CH.
Cada executável foi reconstruído, executado e comparado à saída inicial.
Também foram exercitados variável criada por comando e uso otimizado,
revisão obsoleta, falha na segunda gravação, interrupção real do processo
após a primeira substituição, recuperação, edição concorrente e atualização
da geração. O ensaio no servidor HTTP aplicou e desfez mudanças em dois
PRGs e comparou HRBs. O servidor não foi iniciado.

Limite fundamental: a verificação cobre os perfis e referências observados.
Não prova que referências dinâmicas, ramos inativos do PP, consumidores
externos ou código removido antes da emissão continuarão válidos.

### 87 — Verificação final de escala com os novos eventos

Após ampliar as expressões, o cenário de 12 módulos repetiu 200 alterações,
mediana de 16,94 ms. No XHB, o teste prolongado alternou 200 vezes entre
a inclusão e a remoção de uma função pública no mesmo módulo. Cada índice
foi comparado a um dos dois estados de referência obtidos com análises
completas independentes. Somente um PRG foi recompilado a cada alteração.
Não houve divergência. A mediana local de 204,01 ms ficou acima da meta
experimental de 100 ms. O RSS do processo de teste (incluindo as duas
referências) foi 132.980 KiB nas cinco amostras em intervalos de 40.
Não mede os processos filhos nem constitui prova de ausência de vazamentos.

No servidor HTTP, check_session.py mediu 250 ms no carregamento inicial,
39,8 ms na atualização sem edição e 194,3 ms na prévia com sessão aquecida.
A transação de escrita tem verificações adicionais. Esses números não
incluem o custo de aplicar uma transação.

### 88 — Reutilização das referências entre módulos

A sessão conserva os fatos de cada unidade e os nomes consultados pelas
chamadas, inclusive as ainda externas. A diferença simétrica dos conjuntos
de exportações inclui o módulo e o slot. Ao mudar uma exportação, o índice
resolve novamente o módulo alterado e os consumidores dos nomes afetados,
com o mesmo resolvedor Harbour. Os testes incluem mudança de slot e criação
de ambiguidade. A descoberta da sintaxe continua no compilador.

Em check_index_scale.py a primeira mediana do XHB caiu de 204,01 para
66,54 ms. Repetindo após a seção 90, foram 72,45 ms em 200 alterações
de um PRG entre 42, com os dois índices completos de referência da seção 87.
As cinco amostras de RSS do processo deram 95.192 KiB. O cenário de 12
módulos mediu 15,14 ms em 200 alterações. O XHB foi analisado em modo
de leitura, sem ensaio de escrita ou cobertura do HBX. A meta de 100 ms
vale para atualização incremental. Na sessão HTTP, a prévia ainda mediu
177,27 ms de mediana em seis execuções.

### 89 — Regeneração e cobertura das reduções

Em árvore limpa, com Bison 3.8.2 e M4 1.4.19, foram regenerados harboury.c
e macroy.c. Para repetir em Linux com GCC, a partir da raiz limpa:

    HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j6
    export PATH="$PWD/bin/linux/gcc:$PATH"
    export HB_AST_PARSER_DIR="$PWD/src/compiler/obj/linux/gcc"
    hbtest
    python3 -B tests/ast/check_native_syntax.py
    python3 -B tests/ast/check_hooks.py
    python3 -B tests/ast/check_transactions.py

Sem HB_AST_PARSER_DIR os observadores usam os arquivos versionados do
Bison 3.0.2. Os dois relatórios de sintaxe coincidiram, inclusive as regras
ausentes. Os 74 módulos de seis projetos cobriram 349 regras. Com hbtest
foram 380. Os exemplos avulsos elevaram a cobertura a 450 e o caso de
laços e DO WITH com argumentos omitidos, referências e macro levou a 460
de 656 (70,1%). A contagem inclui regras numeradas de recuperação de erros.
Cada entrada aceita teve HRB idêntico ao controle no mesmo perfil.
O hbtest comum e o ensaio instrumentado passaram nas 5.033 verificações.

Com -n -m -gh e o include do projeto, 231 de 237 exemplos foram aceitos.
Ambos rejeitaram dupvars.prg, hbinline.prg, keywords.prg, linecont.prg,
lnlenli1.prg e pragma.prg. O teste compara o resultado de compilação e a
ausência de HRB nesses casos. Não verifica equivalência dos diagnósticos.

### 90 — O nome escrito em NEXT

O rastreio .ppt mostrou a aplicação de uma regra padrão de std.ch que
transforma NEXT i em next. O PP faz essa transformação antes de entregar
o comando ao parser. Com os hooks, a expansão padrão simples preserva
a origem física e a grafia do identificador descartado. Com -u o parser
recebe NEXT IdentName diretamente. Em ambos os caminhos a redução do
FOR ou FOR EACH associa a grafia ao nó de controle do próprio laço quando
os nomes coincidem. O evento de papel next não cria uma leitura na VM.

Em FOR i contendo FOR j, um NEXT i interno é aceito e fica intacto ao
renomear i. O NEXT i externo acompanha a renomeação. check_transactions.py
confere as linhas editadas, aplica e desfaz a operação nos dois perfis,
inclusive para FOR EACH. O teste não atribui significado a nomes
divergentes. A recuperação no PP se limita ao identificador simples da
regra padrão. Formas com TO/STEP e comandos personalizados que descartem
tokens ficam fora dessa garantia.

### 91 — Quais reduções ausentes podem carregar referências?

Hipótese: parte das 196 ausências da seção 89 corresponde a fontes aceitos
que usam referências em posições pouco frequentes. Para testar, repetir a
compilação da seção 89 e executar na raiz, com Bison 3.8.2 disponível:

    python3 -B tests/ast/classify_reductions.py
    unset HB_AST_PARSER_DIR
    python3 -B tests/ast/classify_reductions.py

O ensaio repete o corpus original antes de testar fragmentos separados.
Obtém as produções de harbour.y pelo XML do Bison. A regra zero do XML
corresponde ao índice 1 do parser C. Para cada produção confere o símbolo
à esquerda e a aridade com yyr1 e yyr2. A linha é a de yyrline regenerada.
A classificação numérica das ações exige revisão quando mudar harbour.y.
Os dois relatórios foram idênticos com o mesmo controle regenerado.

| Grupo exclusivo entre as 196 ausências | Quantidade |
|---|---:|
| Exercitadas nos casos adicionais, sem contraste de perfil registrado | 66 |
| Exercitadas com diferença demonstrada de perfil | 2 |
| Recuperação, incluindo fechamentos incompatíveis | 60 |
| Diagnóstico explícito de alias ou OTHERWISE duplicado | 25 |
| Internas, $accept e ação intermediária do OTHERWISE duplicado | 2 |
| Intermediárias de alias associadas a caminhos de diagnóstico | 13 |
| Identificadores contextuais | 10 |
| Indexação | 7 |
| Expressões à esquerda em instruções | 6 |
| Diretivas de linha | 3 |
| Argumentos variádicos | 2 |

A união dos casos aceitos chegou a 528/656, com HRBs iguais aos do controle
por entrada e perfil. Os cinco últimos grupos somam 28 regras cuja aceitação
continua em aberto. Uma redução intermediária pode preceder um erro.
Uma tentativa rejeitada tampouco demonstra que a produção é inalcançável.

Em um PROCEDURE Demo(a), FOR EACH x IN @a alcançou 570 e FOR EACH m->x
IN a alcançou 567. Os controles de FOR com macro, propriedade, índice e
parênteses cobriram 291–295. Sink( @m->x ) alcançou 233 enquanto
Sink( @field->x ) foi rejeitado pelos dois compiladores. A aceitação de
um alias não se generaliza aos demais. Priorizar a origem e os vínculos
de @a e @a[1] (235) entre módulos antes de autorizar edições nesses casos.

Dois contrastes reproduzíveis com -n -m -gh no mesmo procedimento:

- BEGIN SEQUENCE e END SEQUENCE em linhas próprias. Com -p+ o PPT mostrou
  a regra padrão transformando END SEQUENCE em end. Com -u a redução 611
  recebeu ENDSEQ. Ambos os fontes compilaram.
- Sink( {=>}[a] ) alcançou 210 no perfil padrão. Com -kc os dois
  compiladores rejeitaram a entrada. Isso não isola o motivo da rejeição.

Os fragmentos verificam aceitação, estrutura e HRB. Não foram executados.
A equivalência dos observadores não prova que toda referência tenha origem
editável ou que o comportamento sobreviva a uma renomeação.

### 92 — Referência ao array e ao elemento em uma regra compartilhada

Hipótese: renomear a variável local a deve alcançar tanto FOR EACH x IN @a
quanto o argumento de UPDATEFIRST a. A chamada de Bump gerada em dois
PRGs deve exigir uma única edição na regra do cabeçalho aninhado.

Primeiro controle em cópia de tests/ast/hooks/project. Com a regra abaixo,
a tentativa de somar 10 ao argumento falhou em execução com BASE/1081.

    #xcommand UPDATEFIRST <items> => Bump( @<items>[ 1 ] )

ValType do argumento retornou A. Com -p, app.ppo mostrou Bump( @a ).
Os colchetes delimitavam um grupo repetível do resultado. Sem marcador
dentro de [ 1 ], o PP emitiu o grupo zero vezes. Veja o [dicionário de
marcadores](pp-expansion.md#9-dicionário-de-marcadores-do-pp). Para produzir
a indexação literal, o teste usa a regra seguinte em update.ch:

    #xcommand UPDATEFIRST <items> => Bump( @<items>\[ 1 \] )

Com -p+ o PPT registrou UPDATEFIRST a expandido para Bump( @a[ 1 ] ).
Para reproduzir os dois comportamentos sem diálogo de erro, executar
python3 -B tests/ast/check_transactions.py no perfil da seção 89.
Bump só soma quando recebe um número. Após o incremento no FOR EACH,
a saída começa por 2 3 com a primeira regra e por 12 3 com a segunda.

Na segunda versão, a troca de a por items editou cinco posições em
app.prg, inclusive a captura na linha 8. O homônimo em leftside.prg
ficou intacto. A troca de Bump por Increment editou a declaração em
service.prg e uma origem em update.ch para duas chamadas. A validação
comparou vínculos e HRBs segundo a seção 86. Após cada aplicação e
desfazimento, a saída permaneceu 12 3LLRRP!P e o índice de rotinas
coincidiu com uma sessão nova. O manifesto original voltou após cada undo.
A segunda chamada, em Other, foi compilada e indexada, sem execução.

### 93 — Diretivas que instalam diretivas e o instante da expansão

Hipótese: é possível escolher em qual nível uma regra captura um nome e
em qual nível o PP expande um valor dinâmico. Há precedentes em
[pp.txt](../pp.txt#L535), em [match.ch](../../tests/ast/ppmatch/match.ch#L17)
e no [ChangeLog de 27/06/2008](../../ChangeLog.txt#L183187). Este último
registra uma correção para #command que gera #translate.

Contraprova no Harbour de controle 867e3ca90a. Em pasta temporária,
copiar as linhas 551–559 de doc/pp.txt para exact.prg e executar
harbour exact.prg -gh -p+ -q0. Com os dois pontos e vírgulas após a
seta, o PPT mostrou uma diretiva indireta terminada antes de QOut.
MYCMD Hello expandiu para vazio e houve E0030 em '#'. Trocando apenas
;; por ; no fim da linha, MYCMD Hello gerou QOut com "Hello".
O texto histórico discute propostas. Essa diferença vale para o exemplo
ensaiado, sem implicar uma substituição geral de separadores.

Exemplo reduzido que funciona sem alterações no compilador:

    #xcommand FACTORY <!cmd!> => #xcommand <cmd> \<!fn!> => #xtranslate RUN( \\\<arg> ) => \<fn>( \\\<arg>, __LINE__ )
    #xtranslate VIA( <x> ) => RUN( <x> )
    PROCEDURE Main()
    FACTORY INSTALL
    INSTALL Show
    VIA( 42 )
    VIA( 99 )
    RETURN

FACTORY captura INSTALL. A regra instalada captura Show. A tradução
gerada captura o argumento só quando VIA produz RUN. Para adiar mais
um nível, proteger cada barra e cada abertura de marcador. O teste
acrescenta três comandos geradores externos. As sete escolhas independentes
de prefixo com ou sem x deram 128 combinações. Os nomes foram escritos
por extenso. A equivalência observada não se estende às abreviações.

O [experimento preservado](../../experiments/pp/counter/README.md) reproduz
o spike local experiment/spike-pp-counter em 32226e8c55. A partir da raiz:

    bash experiments/pp/counter/run.sh

A reprodução usou duas cópias limpas de 867e3ca90a. O patch aplicado
recriou include/hbpp.h e src/pp/ppcore.c byte a byte como no spike.
Os testes passaram sem consultar o branch do experimento.

O spike acrescenta um inteiro sem sinal por estado, zerado em hb_pp_reset,
e um DYNVAL que devolve o valor anterior ao incremento. Não introduz API
de callbacks. O hbtest passou nas 5.033 verificações. Na matriz ampliada,
__LINE__ gerou 9 e 10 nos dois compiladores. __COUNTER__ gerou 0 e 1 no
spike. HRBs idênticos entre variantes de cada cenário. A prova em CLP
também comparou o HRB com literais no controle mantendo arquivos e linhas.

O contador avança por expansão. Um include aninhado continuou a sequência,
o ramo inativo não consumiu valor e o módulo seguinte recomeçou do zero.
Uma captura descartada pelo comando já havia consumido um valor.
Em PAIR ; OutStd( __COUNTER__ ), a definição à direita obteve 0 antes
de PAIR gerar duas ocorrências à esquerda, que receberam 1 e 2.
O ciclo externo volta às definições após substituições. Há também ciclos
internos. hb_pp_processCommand pôde encadear TWICE INDIRECT antes da
tradução de INDIRECT, duplicando a grafia. Quando uma tradução gerou
o mesmo texto, TWICE recebeu o número já calculado e duplicou o valor.

Na adaptação de contador/fase.prg, a captura textual deu "ALVO" e "0".
Com GRAVAR gerando #undef e #define, o encadeamento imediato armazenou
__COUNTER__ e duas leituras deram 0 e 1. O separador antes de GRAVAR
permitiu armazenar o literal 2 e as duas leituras deram 2. Para a
refatoração, conservar a origem de cada captura e a ordem das substituições.
O contador não é uma identidade estável entre revisões. Não houve integração
na consolidação, teste de estouro ou garantia de compatibilidade com usos
anteriores do nome.

### 94 — Custos da prévia HTTP com sessão aquecida

Hipótese: a descoberta do perfil ou a cópia explicaria a maior parte da
prévia. Executar python3 -B tests/ast/bench_session_preview.py com o
perfil da seção 89 no branch de consolidação, sem o contador experimental.
O teste usa uma cópia privada de extras/httpsrv, quatro módulos, e renomeia
uhttpd_CookieNew para uhttpd_CreateCookie. As 12 prévias coincidiram com
uma prévia completa independente, sem compactação nem reaproveitamento
na simulação. Nenhum módulo foi recompilado no refresh anterior à simulação.

| Trecho medido | Mediana local em ms |
|---|---:|
| Atualização fora de prepare e scan | 0,968 |
| Cópia e caminhos | 1,134 |
| Perfil | 4,380 |
| Análise inicial em cache | 6,810 |
| Plano e edição em cópia | 0,590 |
| Reanálise da simulação fora dos subprocessos | 51,166 |
| Subprocessos do compilador instrumentado | 48,212 |
| Resolvedor Harbour | 2,652 |
| Comparação após reanálise | 4,130 |
| Prévia completa | 120,914 |

Os intervalos são exclusivos. A mediana do total é calculada separadamente.
O custo dominante está na simulação. A medição ainda agrupa leitura,
decodificação, seleção de fatos e montagem do índice na reanálise.
Antes de otimizar, separar esses custos e comparar novamente os vínculos.

Em seis ciclos separados, a aplicação com revalidação levou 403,603 ms
de mediana e o desfazimento 4,613 ms. O manifesto original voltou em
cada ciclo. Esses tempos excluem a construção das ferramentas, a criação
do plano inicial e o refresh de uma sessão de escrita. O servidor não
foi executado. A meta de 100 ms continua restrita à atualização incremental.

### 95 — Custo de consumir o fluxo do compilador

Hipótese: a decodificação por registro explica boa parte dos 51 ms da
seção 94. Repetir python3 -B tests/ast/bench_session_preview.py com o
perfil da seção 89. As medições envolvem funções inteiras por módulo
para evitar um cronômetro por registro. O tempo restante em trial scan
inclui validação de entradas, montagem do índice e liberação de objetos.

Em 12 prévias, antes da alteração, leitura e separação das linhas levaram
1,486 ms, JSON 29,048 ms, seleção 6,541 ms e coleta dos fatos 1,374 ms
(medianas). Uma comparação alternada de 16 execuções por opção deu
29,81 ms para JSON a partir de bytes e 23,67 ms convertendo antes para
UTF-8. O ensaio alternado usou uma lista intermediária de strings.

A versão mantida converte uma linha por vez com surrogatepass, evitando
detectar a codificação a cada registro. O contrato é o JSONL UTF-8 do
compilador. Continuam a verificação de início e commit e o repasse dos
bytes originais ao resolvedor. Para repetir o controle, usar json.loads(line)
em decode_stream com a mesma instrumentação em cópia temporária.

Na versão final, as medianas de 12 prévias foram 1,459 ms de leitura e
separação, 24,418 ms de JSON, 5,387 ms de seleção e 1,222 ms de coleta.
Total de 114,865 ms, incluindo 47,802 ms nos subprocessos do compilador.
Todos os planos coincidiram com a prévia completa. Não atribuir toda
a diferença de tempo total ao JSON. Em 200 atualizações por cenário,
check_index_scale.py mediu 11,43 ms em 12 módulos e 44,32 ms no XHB,
com equivalência às referências completas.

### 96 — Mudança de perfil e falhas após a escrita

Hipótese: um plano válido pode se tornar inseguro sem mudar os PRGs.
Em python3 -B tests/ast/check_transactions.py, uma cópia de hooks/roles
usa a classe Catalog gerada por hbclass.ch. Com Price literal no seletor,
o plano troca a função pública e a captura no PRG. Ao acrescentar
-DSHARED_SELECTOR apenas ao HBP, a mesma captura passa a gerar chamada,
texto e seletor. O executável imprime "function Price original".
A revalidação recusa a aplicação com shared-origin antes de criar o
registro de recuperação. Restaurado o perfil, aplicação e undo preservam
"function original" e os bytes do cabeçalho. A verificação abrange o perfil
ativo, sem garantia sobre uma mudança posterior para o ramo inativo.

Outra hipótese: uma falha de índice após a escrita exige repetir a escrita.
A injeção de OSError em index_session.scan após apply e após undo mostrou
que a escrita já terminara. O resultado conservou applied ou restored e
informou refreshError, ready falso e geração inalterada. Find foi recusado.
Bastou refresh para recuperar o índice, igual ao de uma sessão nova em
ambos os casos. O registro existia apenas depois da aplicação.

Por fim, o processo filho saiu após a primeira substituição durante undo.
O manifesto intermediário diferiu tanto do inicial quanto do aplicado.
Repetir undo com a mesma revisão restaurou o manifesto e removeu o
registro. Os dois observadores da seção 89 produziram relatórios iguais.
A prova exercita interrupção de processo em Linux, sem simular perda
de energia ou garantir atomicidade do conjunto de arquivos.

### 97 — STEP e TO como delimitadores e nomes no mesmo FOR

Hipótese: se o léxico devolve STEP ou TO, o consumidor pode perder uma
referência ao supor que todo token desse tipo é um delimitador. Repetir
python3 -B tests/ast/classify_reductions.py e
python3 -B tests/ast/check_transactions.py no ambiente da seção 89,
depois repetir sem HB_AST_PARSER_DIR. O caso está em
[contextual.prg](../../tests/ast/hooks/contextual.prg).

    LOCAL step := 2, to := 5, i
    FOR i := 1 TO to STEP step

Na linha 3 do arquivo, o léxico entrega TO nas colunas 14 e 17 e STEP
nas colunas 20 e 25, contando bytes desde zero. Só 17 e 25 são filhos
de IdentName (regras 109 e 108). O PPO mantém a linha nos dois perfis.
O PPT padrão registra NEXT step e NEXT to convertidos em next.
Com -u, o parser recebe os nomes no fechamento.

Antes da alteração, a origem dos quatro terminais na árvore concreta
era zero. As declarações e os vínculos já tinham as posições corretas.
O filtro do observador de shift em native_syntax.py descartava a origem
fornecida pelo léxico. O observador agora repassa essa informação para
os sete tipos de token exercitados, inclusive nos usos como delimitador.
A redução distingue o papel. O planejador continua usando os vínculos
do compilador. Nenhuma mudança na gramática ou nas regras do PP.

Em cada perfil as trocas independentes de step por stride e de to por
limit editaram quatro trechos cada. Declaração, uso na linha 3, controle
de outro FOR e NEXT correspondente. O programa imprimiu 135 antes, depois
e após cada undo. A validação comparou HRBs e vínculos e o manifesto
original foi restaurado. A prova trata nomes simples, sem generalizar
para regras personalizadas ou sufixos TO e STEP em NEXT.

Nos dois perfis, LOCAL seguido do nome e uma leitura em OutStd também
exercitaram 112, 114, 115, 116 e 117 (IN, EXTERN, DYNAMIC, ANNOUNCE e
LOCAL). O teste cruza a origem de cada nome reduzido com declaração e
uso. Para EXIT, STATIC e _PROCREQ_ nas mesmas posições, complex.c
devolve IDENTIFIER e a redução é 107. As regras 111, 119 e 123 continuam
sem observação. Esses casos não demonstram que sejam inalcançáveis.

O corpus original permanece em 460/656. Com os casos adicionais das
seções 91 e 97 são 535/656. Das 28 pendências de aceitação restam 21.

### 98 — Indexação de literais, perfil de compilação e despacho de []

Hipótese: as sete ausências de VariableAt poderiam resultar de perda
de referências na redução. Para discriminar rejeição e perda de vínculo,
executar python3 -B tests/ast/classify_reductions.py no perfil da seção 89.
Em cada caso V representa uma das sete expressões do teste.

    FUNCTION Demo( n )
       LOCAL i := 1
       RETURN { V[ i ], {|| V[ n ] } }

Com -n -m -gh, o controle emitiu E0038 para número, NIL, data, timestamp,
string, bloco e lógico. Sem as regras padrão (-u) ambos os compiladores
também rejeitaram os sete casos. Com -ks, com ou sem -u, as 14 compilações
por compilador passaram. Cada par de HRBs coincidiu e cada fluxo mostrou
duas reduções da regra correspondente (203–209). As posições na linha 3
apontaram para os símbolos declarados, com captura apenas do parâmetro n.
Em [hb_compExprNewArrayAt](../../include/hbexpra.c#L648), HB_SUPPORT_ARRSTR
dispensa o teste HB_EA_ARRAY_AT sobre a base e mantém o teste do índice.

A aceitação de "abc"[ i ] com -ks sugeria que bastaria a opção para ler
o segundo caractere. A execução refutou essa previsão. Em uma prova com
i igual a 2 e recuperação de erro por expressão, as sete bases produziram
BASE/1068. A [VM](../../src/vm/hvm.c#L5381) tenta o operador de indexação
antes de emitir o erro. A redução de string com índice numérico constante
em [hbexprb.c](../../include/hbexprb.c#L1373) está sob #if 0 nesta revisão.

Contraprova reproduzível em tests/ast/hooks/indexing com dois PRGs.
Executar python3 -B tests/ast/check_transactions.py. A primeira chamada
de ReadText( 3 ) captura o erro 1068. EnableText associa ao tipo CHARACTER
uma classe com operador [] implementado por SubStr. A segunda chamada à
mesma rotina imprime b e c, respectivamente para i e n. A escolha de
retornar caracteres é da classe usada no teste. O exemplo não atribui
essa semântica à opção -ks nem cobre outros operadores instalados pela aplicação.

Cada uma das duas renomeações editou a declaração e o uso esperado,
preservou vínculos e HRBs e manteve a saída 1068b c antes, depois e após
undo. O manifesto original foi restaurado. O corpus inicial continua em
460/656. Com os adicionais são 542/656, incluindo nove casos classificados
por contraste de perfil. Restam 14 das 28 pendências da seção 91.

### 99 — Critério de escolha do perfil e o caso de -ks

Decisão de pesquisa de Diego. Para aplicações novas, priorizar construções
com intenção explícita e erros detectáveis na compilação. Ao estudar
práticas herdadas que se deseja abandonar, procurar um alerta de migração
útil. A compatibilidade total com Clipper não determina o perfil recomendado.
Preservar o perfil efetivo ao trabalhar sobre programas existentes.
A [política do roteiro](roadmap.md#política-para-aplicações-novas-e-para-a-pesquisa)
orienta os próximos ensaios. Não houve alteração dos padrões do compilador.

O histórico em doc/oldnews.txt descreve strings como arrays de bytes.
A ajuda atual de harbour -k? descreve atribuição indexada em todos os
tipos. A seção 98 mostrou que a opção também afeta leituras. Para verificar
se muda a geração de código, usar três PRGs separados em diretório temporário:

    FUNCTION Literal( i )
       RETURN "abc"[ i ]

    FUNCTION Variable( i )
       LOCAL c := "abc"
       RETURN c[ i ]

    PROCEDURE SetAt( a, i )
       a[ i ] := 7
       RETURN

Compilar cada PRG com -n -m -w3 -gh no padrão, com -ks e com -ks-.
Comparar os HRBs do mesmo PRG. Repetir SetAt com -gc2 em lugar de -gh.
O padrão e -ks- rejeitaram a leitura literal com E0038. -ks aceitou.
A leitura via variável passou sem aviso nos três casos, com HRBs idênticos.
Na atribuição, padrão e -ks- produziram o mesmo HRB. Com -ks houve mudança
de HB_P_PUSHLOCALNEAR para HB_P_PUSHLOCALREF na base antes de HB_P_ARRAYPOP.
Ver [emissão da atribuição](../../include/hbexprb.c#L1508). A diferença
de p-code não demonstra mudança de resultado para todo array.

Manter -ks desligado para código novo. A opção relaxa uma verificação e
não instala o operador na VM. Tratar a seção 98 como contraprova para
projetos que adotam despacho escalar deliberadamente. Os 542/656 são a
união histórica de perfis. Não se obtém a cobertura do perfil recomendado
por simples subtração de sete regras, pois o corpus inclui outros perfis.
Fica em aberto um alerta para a leitura via variável quando houver evidência
do tipo e do contexto de despacho. Recusar toda indexação de variável
atingiria também arrays e hashes legítimos.

### 100 — Retomar o plano pelo vínculo eliminado na redução

O perfil de aplicações novas permanece no modo Harbour, com -ks desligado.
O histórico do -ks também contempla sobrecarga de [] em tipos escalares
e passagem da base por referência. O commit b5d010fbeb, de 01/10/2007,
removeu os caminhos diretos de leitura, escrita e referência de caracteres
da VM, no trabalho de transferir compatibilidade para a biblioteca XHB.
Essa finalidade é legítima para quem a escolhe. O perfil recomendado não
habilita a opção globalmente. Ver ChangeLog.txt, entradas de 28/09 e
01/10/2007. A discussão não abre tarefa de implementar indexação de strings.

Hipótese: as seis produções LeftExpression em aberto podem ocultar usos.
O teste left_expressions em classify_reductions.py usa -ks- e compara
aceitação e HRBs do compilador de controle e instrumentado. As seis bases
aceitam um envio :Test(), exercitando 298, 299, 305, 306, 308 e 314.
Somente o elemento de array literal e o IIF dos casos ensaiados aceitaram
a atribuição direta. Os envios foram compilados, sem execução.

O contraexemplo com maior relevância para refatoração já ocorre sem flags
de compatibilidade. Criar um HBP e um PRG em pasta temporária e executar,
a partir da raiz do fork:

    d=$(mktemp -d)
    printf '%s\n' -ks- case.prg > "$d/case.hbp"
    printf 'FUNCTION Demo(a,b,i)\n   RETURN {a,b}[1]\n' > "$d/case.prg"
    python3 -B tests/ast/rename_transaction.py "$d/case.hbp" case.prg b renamed --variable case.prg:1:16

A prévia aceita editar apenas a declaração de b. O mesmo ocorre trocando
a expressão por iif(.T.,a,b). Com {a,b}[i] a prévia inclui declaração
e uso. O HRB idêntico após a edição incompleta explica por que a verificação
transacional atual passa. Se mais tarde o índice ou a condição mudar,
a ocorrência física deixada para trás poderá ter outro destino.

O evento expression anterior à redução já contém nome, nó e origem
de b nos dois casos constantes. O evento binding correspondente está
ausente. Em hbexprb.c, hb_compExprUseArrayAt extrai a expressão escolhida
e libera o restante. Para corrigir a lacuna, investigar uma consulta
de vínculo somente para observação, com escopo efetivo antes do descarte.
hb_compVariableFind tem efeitos de compilação, especialmente na captura
de locais. Não basta chamá-la indiscriminadamente no observador. Verificar
slot, sombreamento, captura, rotinas e origem em CH sem modificar HRB.
Quando a identidade não puder ser demonstrada, explicitar a ocorrência
e a incerteza na prévia. Não presumir que todos os nomes iguais são usos
da declaração escolhida.

Com as seis novas regras, a união histórica de perfis chega a 548/656.
Restam oito casos de aceitação em aberto. A perda de vínculo demonstrada
tem precedência sobre aumentar a contagem de reduções.

### 101 — Identidade léxica de variáveis descartadas

Hipótese: a mesma busca de variáveis do compilador pode fornecer a
identidade antes do descarte sem criar referências de execução. A busca
em hbmain.c passou a compartilhar um modo de observação que não altera
iUsed, não cria slots destacados e não emite erros de acesso. O caminho
normal de hb_compVariableFind continua usando a busca com seus efeitos
originais. O observador usa esse modo somente nos descartes de elemento
de array literal e ramo de IIF constante. Percorre os operandos de valor
(binariedade, unários, referências, índices e listas) do nó descartado.
Um evento discardedBinding do protocolo 7 traz o símbolo de declaração,
a origem e o escopo, sem inventar slot de VM. O índice consome esses fatos
e os compara na simulação. O leitor Harbour aceita os fluxos anteriores,
enquanto a prévia exige o novo protocolo para evitar uso inadvertido de
um observador antigo.

Reprodução em check_transactions.py, função check_discarded. Dois PRGs
incluem o mesmo CH e executam PICK(a,b+1), IIF com condição constante e
blocos com captura e sombreamento. Trocar o parâmetro b da rotina edita
quatro posições. Trocar o parâmetro homônimo do bloco edita duas. A
validação compara os HRBs e todos os vínculos do perfil. A execução
imprime 16 6 antes, depois e após undo. O manifesto original volta.
Trocando a captura do segundo argumento por b literal no CH, a prévia
recusa a edição devido às duas declarações que compartilham a origem.

Para discriminar observação de captura de execução, a função também
compila LOCAL b não usado, mencionado apenas em {|| {a,b}[1]}. Com -w3
o controle e o observador emitem W0003 para b, geram HRBs idênticos e o
evento descartado identifica a declaração sem slot de execução.
Um compilador convencional reconstruído por ligação dos fontes C
alterados com as bibliotecas existentes também produziu o mesmo aviso
e HRB do controle anterior nesse fragmento.

Limites. A mudança cobre os descartes indicados e operandos de valor
percorridos. Não resolve nomes de rotina, aliases, macros ou escopo de
um bloco inteiro descartado. Há outras reduções que podem eliminar
referências. Em particular, repetir a prova da seção 100 com dois PRGs:

    FUNCTION Demo()
       RETURN iif(.T.,1,Worker())

e, no segundo PRG:

    FUNCTION Worker()
       RETURN 2

A prévia de Worker para NewWorker ainda edita só a declaração. O nome
presente em uma expressão descartada precisa de evidência de resolução
final, inclusive rotina estática e pública noutro módulo, sem criar
símbolo fictício na tabela da VM. Essa é a próxima tarefa, antes de
retomar as oito produções com aceitação em aberto.

Passaram check_hooks (incluindo 5.033 verificações do hbtest instrumentado),
check_session e check_index_scale. check_transactions e classify_reductions
passaram com os observadores 3.8.2 e 3.0.2, com relatórios iguais.
Em check_index_scale, 200 atualizações por cenário deram medianas de
14,36 ms em 12 módulos e 57,43 ms em 42 módulos XHB. A carga inicial HTTP
foi 236,99 ms. Houve 6 atualizações sem edição com mediana de 15,6824 ms
e 6 prévias de 134,7776 ms. Parte da rodada coincidiu com compilações
locais de verificação. Os números não isolam o custo da mudança.
