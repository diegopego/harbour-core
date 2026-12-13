# Separar despacho dinâmico do código comum

A entrada experimental de refatoração exige a política -kn para cada .prg
informado. A compilação normal continua compatível com projetos que ainda
não adotaram a política. Para detectar violações também no build, use -kn
no projeto hbmk2, ou -knp para acrescentar a restrição de PRIVATE.

## Exemplo executável

Com o Harbour desta branch já compilado em Linux/GCC, execute na raiz
do repositório. Os dois projetos hbmk2 usam -knp. Somente adapter.prg
tem a permissão explícita. A biblioteca compartilha a VM da aplicação.

```sh
export PATH="$PWD/bin/linux/gcc:$PATH"
export LD_LIBRARY_PATH="$PWD/lib/linux/gcc${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
cd tests/ast/boundary
hbmk2 isolated.hbp
hbmk2 application.hbp
LD_LIBRARY_PATH="$PWD:$LD_LIBRARY_PATH" ./application
```

O resultado é `14 14 21 U`. A aplicação usa apenas chaves de serviço e
valores. A biblioteca oferece uma função pública, RunService. Ela executa
a chamada por nome, o módulo compilado em memória ou o bloco montado por
concatenação e recebe argumentos separados. O último resultado mostra a
rejeição de uma chave desconhecida. A multiplicação é apenas um exemplo
controlado. Em código novo, para uma regra fixa basta uma função comum.

- [main.prg](../../tests/ast/boundary/main.prg) pede um serviço por chave.
- [services.ch](../../tests/ast/boundary/services.ch) define PRICE, FORMULA e DISCOUNT.
- [adapter.prg](../../tests/ast/boundary/adapter.prg) declara
  `#pragma ALLOWDYNAMIC(ON)` antes de incluir o cabeçalho. Resolve apenas as
  chaves previstas e devolve o resultado. A chave desconhecida ApiPrice
  devolve NIL. O texto compilado é fixo e o argumento é passado como dado.
- [pricing.prg](../../tests/ast/boundary/pricing.prg) expõe ApiPrice e
  mantém NetPrice como função STATIC. O contrato público inclui o nome
  ApiPrice, a convenção de chamada e o significado do retorno.

Quando todos os destinos são conhecidos, prefira chamar ApiPrice diretamente
no SWITCH. O exemplo usa deliberadamente Do e HRB para testar os caminhos
legados. Evite interfaces genéricas como Run(cCodigo) e Invoke(cNome).
Elas espalham os nomes ou o código textual pelos consumidores. Devolver um
bloco compilado, um símbolo ou um objeto que altera o sentido de Eval também
transfere parte do comportamento dinâmico ao chamador.

## Regra de isolamento

O perfil -kn veda Eval inclusive em `Eval( {|| 1} )`, `Eval( b, n )`
e `Eval( @Foo(), n )`. Também veda as mensagens :Eval e :Exec e os
callbacks enumerados em [dynamic.md](dynamic.md). Um método de negócio
homônimo pode ser afetado. A criação de um bloco literal isoladamente
continua permitida. A validação ocorre após o pré-processamento, inclusive
quando um comando .ch produz a chamada.

O pragma é local ao .prg raiz. Não se propaga aos demais fontes da mesma
biblioteca. O compilador não obriga o uso de uma biblioteca física nem
proíbe outro módulo de declarar sua própria exceção. Verifique a lista
manual no inventário do projeto para controlar essa convenção.

## Verificar o conjunto de módulos

Na raiz, após o build Linux/GCC, execute

```sh
python3 -B tests/ast/index.py --refactor --no-private \
  tests/ast/boundary/main.prg tests/ast/boundary/pricing.prg \
  tests/ast/boundary/adapter.prg
```

Informe os .prg raiz da configuração. A opção -m mantém as unidades
separadas. Repita para outros perfis com -D e diretórios de inclusão -I.
O comando não descobre automaticamente projetos hbmk2 nem grava arquivos.

| mode | Interpretação |
|---|---|
| ordinary | Compilou sob a política, sem exceção. localCandidates lista apenas vínculos locais observados com posições no próprio .prg |
| manual | O compilador confirmou ALLOWDYNAMIC ou ALLOWPRIVATE ativo. O módulo inteiro fica fora da lista de candidatos |
| invalid | Erro de compilação, inclusive E0079. O comando sai com código 1 e inclui os diagnósticos |

O relatório usa os pragmas vistos pelo compilador, inclusive dentro de
#ifdef. O índice básico de leitura e --dynamic continuam disponíveis para
investigação. A opção --no-private acrescenta -kp. ALLOWPRIVATE por si só
não libera macros. Uma permissão ativa é uma escolha do autor do módulo
e não depende de haver uma chamada dinâmica na configuração atual.

A lista includes identifica consumidores e manualConsumers por arquivo.
Um .ch compartilhado exige revisar também o adaptador. Este inventário não
oferece edições em cabeçalhos. Os intervalos de localCandidates são em
bytes, com fim exclusivo. São pistas para planejar a edição, sem garantia
de cobertura, de ausência de captura ou de que uma renomeação seja segura.

## Compilação em execução e contratos

hb_compileFromBuf recebe o texto de um módulo e pode devolver um HRB em
memória. hb_hrbRun executa o módulo. hb_macroBlock compila uma expressão
para um bloco. A política -kn abrange também hb_compile e hb_compileBuf,
incluindo referências diretas a essas funções. Consulte
src/compiler/hbcmplib.c, src/vm/runner.c e src/vm/macro.c.

O teste [boundary_test.py](../../tests/ast/boundary_test.py) altera apenas
cópias temporárias. Renomeia nRate usando as posições do compilador e troca
NetPrice por CalculatePrice no exemplo conhecido. Os resultados permanecem
iguais. Ao trocar também o nome público ApiPrice sem atualizar o adaptador,
o executável compila e falha com 1001. O índice ainda não identifica todos
os nomes públicos usados por texto. Mantenha testes para as entradas públicas
do adaptador e revise mudanças nos seus contratos.

As restrições são sintáticas e não constituem isolamento de execução.
Dados externos, extensões C, bibliotecas, callbacks e RDD podem introduzir
referências fora do inventário. Veja [dynamic.md](dynamic.md) e
[forms.md](forms.md) para os exemplos e limites conhecidos.
