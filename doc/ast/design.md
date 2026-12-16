# Proposta de design para um Harbour refatorável

Decisão experimental 19. Esta é uma especificação para discussão. A sintaxe
dos exemplos marcados como proposta ainda não foi implementada. O teste
[collections.prg](../../tests/ast/collections.prg) usa o Harbour atual.

## Uma assinatura como fonte de informação

A função pública declara os tipos que recebe e devolve, as operações que pode
realizar nos argumentos e as condições que promete respeitar. O compilador,
o refatorador e a IDE consomem a mesma representação. A assinatura pode vir
de um DECLARE em .ch compartilhado ou da definição no .prg. Se houver duas
declarações, verificar a concordância. Uma assinatura gerada não deve virar
uma segunda cópia editada à mão.

Exemplo proposto de função livre. O domínio Centavos admite inteiros dentro
de uma faixa definida pelo projeto. A multiplicação e a soma devem respeitar
a faixa. A sintaxe de domínio ainda precisa de uma especificação numérica.

```harbour
RECORD Item
   Quantidade AS INTEGER
   Preco AS Centavos
   INVARIANT Quantidade > 0
   INVARIANT Preco >= 0
ENDRECORD

PURE FUNCTION Total( IN itens AS ARRAY OF Item ) AS Centavos
   ENSURE RESULT >= 0
   LOCAL soma AS Centavos := Centavos( 0 )
   LOCAL item AS Item
   FOR EACH item IN itens
      soma := soma + item:Preco * item:Quantidade
   NEXT
   RETURN soma
```

PURE permite locais mutáveis como soma. Proíbe efeitos observáveis fora
da chamada, inclusive alteração dos argumentos, acesso implícito à área de
trabalho, leitura de estado global mutável e callbacks de efeitos desconhecidos.
Uma função que escreve no banco pode ter tipos e contratos sem ser pura.

## Identidade e estrutura

| Necessidade | Regra proposta |
|---|---|
| Identidade de domínio | Tipos nomeados distinguem ClienteId de PedidoId e Centavos de Reais. Conversões explícitas |
| Dados próprios | RECORD fechado, imutável por padrão, com campos nomeados e invariantes. Sem despacho de mensagens |
| Dados externos | SHAPE aberto descreve apenas os campos ou métodos exigidos. Admite membros extras |
| Ausência e alternativas | NIL explícito na assinatura. União fechada com análise de exaustividade no MATCH |
| Objetos | Continuam com classes, herança, métodos e operadores. SATISFIES opcional dá identidade a um vínculo com um contrato |
| Funções | Assinatura de parâmetros, resultado e efeitos. Um bloco pode capturar estado mutável |

Um registro e um objeto podem oferecer a mesma leitura. O compilador deve
distinguir acesso a campo de envio de mensagem mesmo que a grafia seja igual.
A decisão de aceitar o operador de acesso em -kf3 depende dessa distinção.
Uma propriedade implementada por um método precisa de efeitos conhecidos.
Não transformar uma chave textual qualquer de um hash em campo refatorável.

Compatibilidade estrutural permite passar um valor. Para renomear um membro
em vários tipos, exigir evidência do vínculo, por exemplo uma implementação
declarada, herança ou identificação do receptor. O índice registra separadamente
as compatibilidades observadas e os vínculos declarados. Se um novo nome
quebra compatibilidade estrutural, mostrar os consumidores afetados. Duas
ocorrências de Output em classes diferentes não autorizam uma troca conjunta.

## Como valores entram e saem das funções

No Harbour tradicional, passar uma coleção por valor compartilha o conteúdo.
A variável do parâmetro é separada. Com @ o parâmetro referencia a variável
do chamador. Atribuição a objetos pode ainda invocar um operador.
Preservar esse comportamento nos módulos legados.

No perfil proposto com contratos, separar permissão de escrita, estabilidade
e identidade da variável. Os modos abaixo se aplicam a parâmetros.

| Modo | Alterar elementos | Substituir variável do chamador | Política de compartilhamento |
|---|---|---|---|
| IN | Não | Não | Leitura transitiva, sem copiar. Outra referência pode alterar o valor |
| MUT | Sim | Não | Autoriza alterar conteúdo compartilhado. Chamada marca MUT explicitamente |
| INOUT | Sim | Sim | Exige @ no ponto de chamada. Verificar tipo de entrada e de saída |
| COPY | Sim, na cópia | Não | Grafo de dados isolado. Custo explícito |

IN é o padrão somente no perfil novo. Um valor derivado de IN, inclusive
um filho retirado de um hash, conserva a restrição. Proibir escrever por
índice, passar o filho como MUT ou INOUT, exportar um alias gravável ou
capturá-lo em bloco que possa escrever. Não permitir que a mesma coleção
seja passada como IN e MUT na mesma chamada quando o contrato exige estabilidade.
Se o compartilhamento não for decidível, exigir verificação ou uma cópia
explícita nessa fronteira. A escrita permitida em MUT exige tipos compatíveis
nas duas direções. Covariância só para leitura.

Dois conceitos independentes completam os modos de parâmetros.

* LET fixa a associação local. Não congela automaticamente o conteúdo.
* FROZEN T garante estabilidade transitiva dos dados. Criar por construção
  imutável ou por snapshot isolado. Nunca congelar de surpresa um objeto de
  terceiros. Iniciar com dados simples, registros, arrays e hashes acíclicos.
  Preservar referências internas repetidas. Rejeitar ciclos inicialmente com
  diagnóstico explícito, além de objetos arbitrários, ponteiros e blocos
  capturando estado, até existir uma política segura de isolamento.

Um snapshot pode usar compartilhamento interno quando for comprovadamente
seguro. Cópia sob escrita é uma possível otimização futura. Alterar esse
comportamento globalmente quebraria código que depende de aliases.

### Dois obstáculos concretos

Com HB_HAUTOADD_ACCESS, consultar uma chave ausente insere um elemento.
Em IN usar consulta que não insere ou exigir um hash configurado sem esse
efeito. Em FROZEN proibir inserção implícita e alterações das opções do hash.

AClone preservou aliases internos e ciclos nos testes de dados. Um bloco
clonado continuou alterando o array externo capturado. Uma cópia genérica
não garante isolamento de todo o estado acessível. O mesmo cuidado se aplica
a chamadas C, setters e operadores como o := de Money.

## Comportamento verificável

REQUIRE é obrigação do chamador. ENSURE é obrigação do fornecedor. INVARIANT
vale na construção e nas saídas públicas que exponham o valor. Em herança,
não fortalecer pré-condições nem enfraquecer pós-condições. Predicados devem
ser puros. Registrar a origem da condição e a chamada que falhou.

OLD exige capturar o valor anterior, antes da primeira escrita. Para
`OLD( Len( itens ) )`, basta salvar o inteiro. Para `OLD( itens )`, guardar
outra referência seria incorreto. Exigir snapshot ou valor já congelado.
Avaliar o resultado uma vez antes das pós-condições. Não executar condições
com efeitos como parte da migração.

Exemplo proposto de atualização intencional, com limite de escopo da garantia.

```harbour
PROCEDURE Incluir( MUT itens AS ARRAY OF Item, IN novo AS Item )
   ENSURE Len( itens ) == OLD( Len( itens ) ) + 1
   AAdd( itens, novo )
   RETURN
```

Para armazenar novo sem promover uma referência de leitura a gravável,
Item deve ser um valor imutável ou ser copiado. A condição prova a mudança
de comprimento. Conferir o conteúdo do elemento requer outra condição.

## Migração e implementação

1. Manter tudo opcional. A branch já experimenta -kn, -kp, -kf e -kt
   para aspectos distintos. Não alterar os níveis existentes. Separar
   exigência de anotações, verificação de tipos, efeitos e contratos.
2. No índice, manter para cada símbolo a origem física no .prg ou .ch,
   a expansão ativa, o tipo declarado, o tipo deduzido e os efeitos conhecidos.
   Registrar os caminhos de leitura e escrita, inclusive por referência.
3. Primeira prova de implementação com IN e MUT em funções livres. Usar
   as duas coleções, seus filhos, AAdd, ASize, ADel, opções de hash, chamadas
   por @, blocos e funções externas. Comparar compilação e execução. Começar
   com auditoria para distinguir escrita comprovada de efeito desconhecido.
4. Em um perfil estrito, resolver incerteza com verificação na fronteira
   quando possível. Se um módulo externo puder reter ou alterar uma coleção,
   checar o tipo só na volta é insuficiente. Usar fachada com isolamento
   explícito ou informar qual garantia falta. Não presumir pureza.
5. Acrescentar registros, contratos e famílias de membros com testes reais.
   Exercitar escala em Money, parâmetros posicionais em hbdoc e Output em
   hbhttpd. Adiar sintaxe de MATCH e otimizações de cópia até estabilizar
   essas regras.

## Referências de projeto

- [Eiffel, contratos e herança](https://www.eiffel.org/doc/eiffel/Design_by_Contract_and_Assertions)
- [Racket, fronteiras de contrato](https://docs.racket-lang.org/guide/contract-boundaries.html)
- [PureScript, registros abertos](https://book.purescript.org/chapter4.html)
- [OCaml, objetos abertos](https://dev.realworldocaml.org/objects.html)
- [F#, assinaturas](https://learn.microsoft.com/en-us/dotnet/fsharp/language-reference/signature-files)
- [Python, protocolos e atributos mutáveis](https://typing.python.org/en/latest/reference/protocols.html)
