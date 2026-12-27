# Cliente Harbour para fluxo de valores

O [cliente cumulativo](../51-55-calls/client.prg) aceita `forward` ou
`backward` além das direções do grafo de chamadas. Compile com Harbour
Linux/GCC e `hbmk2` a partir da raiz do repositório.

```bash
area=$(mktemp -d /tmp/hbci-value-client.XXXXXXXX)
bin/linux/gcc/hbmk2 experiments/upstream-intelligence/51-55-calls/client.prg \
  "-o$area/client" -gtcgi -quiet -w3 -es2
# CLI, projeto, estado e perfil são os mesmos da consulta instalada.
"$area/client" "$cli" "$project" "$state" app backward Main
# Copie o ID do nó binary de Main para rastrear a expressão a + 20.
"$area/client" "$cli" "$project" "$state" app backward Main 32 "$consumer_id"
# Copie o ID do nó write de B para rastrear seus consumidores.
"$area/client" "$cli" "$project" "$state" app forward Main 32 "$b_id"
"$area/client" "$cli" "$project" "$state" app backward Main 32 "$consumer_id" "$snapshot"
```

O cliente valida `hbci.value-flow` versão 1, mantém o snapshot entre
páginas e agrega `rows`. Os campos `first_missing` e `state` indicam
fronteiras sem evidência e provedores possíveis. Em `Branches`, escolha um
nó de leitura de X e use o percurso reverso para listar as escritas
possíveis. Em `Binding`, siga o quinto argumento para encontrar o
consumidor dinâmico do bloco. O estado `stale` sai com código 4 e
diagnóstico. Informe o snapshot explicitamente para ler histórico retido.
O último argumento opcional define o tamanho da página. O ensaio usa
página unitária para comparar a sequência de IDs com a CLI e o uso normal
emprega 25.
