# Consultar a matriz por CLI

Na raiz do checkout, instale temporariamente o leitor de evidência:

```bash
lab="$PWD/experiments/upstream-intelligence/86-90-explicit-types"
bin=$(mktemp -d /tmp/hbci-types-cli.XXXXXXXX)
install -m755 "$lab/evidence" "$bin/hbci-types-evidence"
"$bin/hbci-types-evidence" "$lab" results/matrix.json split-declared-w3-mutant
```

O JSON identifica snapshot, perfil, comando, produto, saída, classe e
primeira falha observada. A consulta lê a execução arquivada. Confira o
gabarito em ORACLES.md após responder. A reprodução integral requer
os binários locais do Harbour e namespaces para os ensaios sintéticos.

Para confiança, use o mesmo comando com `header-claimed-physical`
ou `provider-review-2`. Para a origem do erro aritmético, combine
`expanded-main-mutant` e `expanded-leaf-mutant` com a execução.

Para consultar inventário de concessões em vez de evidência gravada,
use o [guia do ciclo 13](../81-85-trust/USAGE.md).

Para a associação de locais e parâmetro a IDs oficiais, consulte
[bindings.json](results/bindings.json) ou rode `bindings.sh`.
O script usa a CLI pública da ABI 10 com o perfil `abi10-direct`.
A categoria do símbolo e o tipo anotado têm fontes distintas.
