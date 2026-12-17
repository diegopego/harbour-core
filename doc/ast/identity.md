# O hash que a VM vê e o significado que o programa lhe dá

Nota de projeto de Diego e Codex · hipótese em investigação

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
