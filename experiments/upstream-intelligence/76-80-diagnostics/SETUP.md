# Preparação do perfil intl

Linux x86-64, Python 3.12, Git, Bash, GCC, Bison, patch, make, Harbour compilado no checkout e revisão oficial disponível localmente. Execute na raiz. Para reproduzir os controles de execução isolados, são necessários bwrap, unshare e namespaces de usuário e rede. O perfil abaixo não executa a aplicação.

```bash
area=$(mktemp -d /tmp/hbci-guide.XXXXXXXX)
base="$PWD/experiments/upstream-intelligence"
lab="$base/76-80-diagnostics"
cli="$area/install/bin/hbci"
python3 -B "$base/hbci/install.py" install --prefix "$area/install" --compiler-source "$PWD"
bin/linux/gcc/hbmk2 "$base/51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2
hbci_intl() { "$cli" --project "$PWD" --state-dir "$area/state" --profile intl "$@"; }
hbci_intl init --hbp utils/hbi18n/hbi18n.hbp --hbmk2 "$PWD/bin/linux/gcc/hbmk2"
hbci_intl index
```

A consulta usa o executável temporário, a raiz, o diretório de estado e o perfil. A CLI fornece ajuda, JSON em stdout e erros operacionais em stderr. Após edições atualize o índice. Um snapshot histórico não atesta o estado corrente. O cliente é opcional.

Para a descoberta forneça somente esses caminhos, perfil, revisão, esta referência e DISCOVERY.md. Não forneça o gabarito, resultados, scripts de teste ou o relatório. Descarte o prefixo privado ao terminar.
