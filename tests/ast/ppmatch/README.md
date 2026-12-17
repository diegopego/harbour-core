# Cobertura de variantes no pré-processador Harbour

Protótipo em .ch para Harbour 3.2.1dev r2612110204. A verificação usa o
PP comum. Python gera cenários, compara resultados e mede tempo. No Linux,
a partir da raiz do repositório ou do pacote extraído, execute com os
binários Harbour no PATH e diretórios novos de saída.

```sh
bin=$(dirname "$(command -v harbour)")
python3 tests/ast/ppmatch/provar.py "$bin" resultados
python3 tests/ast/ppmatch/profundidade.py "$bin" medidas
```

## Reproduzir manualmente em uma cópia

Copie os .prg e .ch desta pasta e blocos.ch de ../ppblocks para uma pasta
vazia. Dentro dela, use os comandos abaixo. O programa principal não
depende de blocos.ch. Ele é usado nos ensaios de inspeção e de profundidade.

```sh
hbmk2 main.prg texto.prg duplo.prg -gtstd -quiet
./main
harbour consulta.prg -n -gh -q0
harbour texto.prg -n -gh -p -p+
```

Em [resultado.ch](resultado.ch), acrescente Pendente à lista.

```harbour
UNION Resultado = Sucesso( valor ), Falha( erro ), Pendente( prazo )
```

Sem alterar os consumidores, recompile os dois arquivos abaixo separadamente.
O hbpp também acusa os ramos ausentes sem a intervenção do parser.

```sh
hbpp texto.prg -w
harbour texto.prg -n -gh -q0
harbour duplo.prg -n -gh -q0
```

O primeiro MATCH acusa a ausência em r. O exemplo aninhado aponta b e a.
O teste produz base, missing e fixed em diretórios separados. O último
adiciona os ramos e exercita a terceira variante. Recompile todos os
consumidores do .ch depois de alterar a união.

## Registros e variantes de tamanhos diferentes

A pasta [records](records) contém um segundo programa. Para executá-lo em
Linux, entre na pasta tests/ast/ppmatch/records e use o diretório pai nas
inclusões.

```sh
hbmk2 main.prg leitura.prg -i.. -gtstd -quiet -w3 -es2
./main
```

[tipos.ch](records/tipos.ch) declara dois registros e três uniões. Exemplo
de uma expressão aninhada aceita pelo PP.

```harbour
RECORD Cliente( nome, idade, saldo )
RECORD Pedido( cliente, forma )
UNION Forma = Circulo( raio ), Retangulo( largura, altura ), Vazio, Triangulo( a, b, c )

LOCAL p := NOVO Pedido( NOVO Cliente( "Bia", 25, 8 ), NOVO Forma Retangulo( 2, 4 ) )
```

Declare antes de usar. Os argumentos são posicionais. Para uma variante
sem campos use NOVO Forma Vazio(). Os registros independentes têm pelo
menos um campo. PM_CTOR e RECORD geram uma regra de tradução específica
com um marcador para cada campo. O teste cria também um registro e uma
variante de 32 campos. Essa é uma medida do ensaio, não um limite da sintaxe.

O PP acusa nomes de tipos ou variantes duplicados, campos repetidos e o
campo reservado tipo. Na prova com argumentos de menos ou de mais, a
tradução não casou e o parser emitiu E0030. Nos testes de cobertura, incluir
Quadrado( lado ) somente na declaração fez Area falhar no END MATCH.

**Mudança de representação.** A etiqueta de uma variante passa de Cancelada
para Entrega.Cancelada ou Reserva.Cancelada. Recompile os consumidores em
conjunto. Hashes antigos com etiquetas curtas não casam com os novos ramos.
O ponto integra uma string. O acesso aos campos continua usando colchetes.

No teste Via recebe deliberadamente uma Reserva. A chamada compila.
A etiqueta distinta evita executar o ramo de Entrega. Como a variável de
retorno não recebe valor, Via devolve NIL. Isso não é um diagnóstico
automático de incompatibilidade. Um hash comum pode imitar a etiqueta.
O programa não verifica o tipo ou a existência de cada campo, nem impede
mutações. O acordo entre módulos depende da inclusão da mesma declaração.

## Como as regras mantêm estado

[registro.ch](registro.ch) gera um construtor por variante. Por exemplo,
`NOVO Resultado Sucesso( "ok" )` vira um hash com tipo igual a Resultado.Sucesso e um campo valor.
[match.ch](match.ch) registra uma regra com a lista de variantes da união.
MATCH empilha o identificador do receptor e instala duas regras por caso.
Uma autoriza gerar CASE com a grafia declarada. A outra acusa a ausência
da variante. RAMO consome ambas com #xuncommand. END MATCH percorre a
lista original e aciona os erros ainda pendentes. Em seguida remove as
regras temporárias e restaura a pilha externa. VERIFICAR MATCHES é uma
checagem explícita para detectar blocos deixados abertos.

O PP termina uma linha lógica mantendo as regras do contexto disponíveis
para a próxima. O .prg não é reescrito. [consulta.prg](consulta.prg) usa
#stdout para mostrar PP_PILHA durante a compilação, sem executar a aplicação.
[sonda.prg](sonda.prg) é um segundo teste que conduz uma instância separada
do PP por __pp_Process, uma linha de cada vez. O .ppt registra substituições.
O .ppo contém o resultado e não é o armazenamento do estado.

## Medições e limites

As medições abaixo correspondem à versão inicial do commit facc9ef.
A mediana de 15 execuções após um aquecimento inclui inicialização do hbpp
e gravação do .ppo, sem .ppt. Para cada tamanho há uma versão aninhada e
uma com igual quantidade de blocos em sequência. A profundidade 100 também
foi compilada e executada. O caso falha100 remove um ramo no nível interno.
Os casos de 200 medem apenas o PP. O script grava novas amostras em tempos.csv.

| Profundidade | SEQUENCE aninhado | SEQUENCE em série | MATCH aninhado | MATCH em série |
|---:|---:|---:|---:|---:|
| 10 | 1,18 ms | 1,21 ms | 1,34 ms | 1,31 ms |
| 50 | 2,39 ms | 1,42 ms | 4,37 ms | 2,13 ms |
| 100 | 6,29 ms | 1,78 ms | 12,29 ms | 3,27 ms |
| 200 | 22,42 ms | 2,43 ms | 42,80 ms | 5,48 ms |

Medições locais no Linux GCC da master c3ab0b9. O número de includes
não cresce com os níveis. Copiar a lista a cada transição custa mais
à medida que a pilha cresce. Os tempos não isolam esse custo dos demais.

- A prova cobre nomes de variantes na configuração compilada. Não há
  verificação de tipo, imutabilidade, validação de hashes externos,
  análise de guardas ou garantia de retorno em todos os caminhos.
- Reserve tipo para a etiqueta. A declaração determina a grafia das chaves
  e da etiqueta geradas. Não há verificação nominal dos argumentos.
- Use um identificador simples por MATCH, distinto dos outros receptores
  ativos. Use um comando por linha, nomes sem colisões com macros,
  os delimitadores demonstrados e apenas RAMO para declarar alternativas.
  Não misture CASE, OTHERWISE ou ENDCASE nativos com essa sintaxe.
- O teste cobre o vocabulário do protótipo. Outras regras do PP podem
  reescrever a entrada. Os identificadores PM_ são internos.
