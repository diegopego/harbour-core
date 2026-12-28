# Instalação e referência neutra

Linux x86-64, Bash, Python 3.12, GCC e Harbour do checkout já construído em bin/linux/gcc. Na raiz, em ambiente temporário, prepare a ferramenta e o perfil de leitura. A compilação do cliente é opcional para a tarefa independente.

```bash
area=$(mktemp -d /tmp/hbci-guide.XXXXXXXX)
base="$PWD/experiments/upstream-intelligence"
cli="$area/install/bin/hbci"
python3 -B "$base/hbci/install.py" install --prefix "$area/install" --compiler-source "$PWD"
bin/linux/gcc/hbmk2 "$base/51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2
hbci_rtl() { "$cli" --project "$PWD" --state-dir "$area/state" --profile rtl11 "$@"; }
hbci_rtl init --mode 0 -I include --file src/rtl/alert.prg --file src/rtl/adir.prg --file src/rtl/achoice.prg
hbci_rtl index
```

Entregue à sessão independente apenas caminhos do executável, projeto e estado, perfil rtl11, identificação da revisão e DISCOVERY.md. JSON em stdout e erros de operação em stderr. O índice registra só os PRGs selecionados e dependências observadas. Nenhum aplicativo precisa executar. Descarte a área temporária ao terminar.
