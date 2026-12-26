# Marco 19

A CLI consulta visões de projeto e acrescenta evidências do Make e do
linker sobre as gerações intramódulo. Requer Python 3.10+, SQLite, Git,
GCC, Bison, patch e GNU Make. O adaptador de objeto e link deste recorte
requer Linux x86-64, Clang, GNU binutils e as bibliotecas Linux/GCC já
presentes em `lib/linux/gcc/`, além das dependências de sistema do recorte.
O build do observador usa os fontes oficiais por referência.

## Sessão copiável

Execute a partir da raiz do checkout. Todo arquivo mutável do exemplo fica
na área privada. A limpeza ocorre no fim do bloco, inclusive em erro.
A sessão não executa binários compilados das unidades indexadas.

```bash
(
  set -euo pipefail
  lab="$PWD/experiments/upstream-intelligence/19-project-intelligence"
  area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
  trap 'rm -rf -- "$area"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  export TMPDIR="$area" XDG_CACHE_HOME="$area/cache"
  project() { python3 -B "$lab/project.py" "$area" "$@"; }

  project prepare > "$area/prepare.json"
  cp "$lab/fixtures/"{one.prg,two.prg,duplicate.prg,project.ch} "$area/"
  cat > "$area/demo.json" <<'JSON'
{"project":"demo","view":"default","units":["one.prg","two.prg","duplicate.prg"]}
JSON
  project update "$area/demo.json"
  project uses demo default --name ProjectTwo --details
  project uses demo default --name AmbiguousProvider
  project impact demo default --unit "$area/project.ch"
  sed -i 's/FUNCTION AmbiguousProvider()/FUNCTION RevisedProvider()/' "$area/two.prg"
  project status demo default
  project update "$area/demo.json"
  project uses demo default --name AmbiguousProvider
  project uses demo default --history 1 --name AmbiguousProvider

  project update "$lab/scale.json"
  project functions core rtl-gc3 --name HB_ALERT
  project messages core rtl-gc3 --name SETTLE --unit src/rtl/tgetlist.prg
  project classes core rtl-gc3 --name SETTLE --unit src/rtl/tgetlist.prg --details
)
```

## Build e linguagem do fornecedor

Na sessão anterior, depois de indexar `scale.json`, obtenha o snapshot de
`project status core rtl-gc3` e use seu número no lugar de `SNAPSHOT`.
O resultado de `link` contém o ID a passar como `LINK_ID`.

```bash
project capture SNAPSHOT alert.o colorind.o gtfunc.o
project link SNAPSHOT src/rtl/alert.prg --archive src/rtl/colorind.c src/rtl/gtfunc.c
project uses core rtl-gc3 --name HB_GTALERT --build LINK_ID --details
project builds core rtl-gc3 --id LINK_ID --details
```

O manifesto de replay usa um membro como
`{"path":"/caminho/para/src/rtl/alert.prg","capture":"ID_DO_CAPTURE"}`.
O campo `capture` seleciona a invocação real daquele PRG. O adaptador usa
o observador da sessão, o cwd e as opções registradas, com redirecionamento
dos produtos e geração das trilhas PPO/PPT. O build capturado e o replay
continuam identificáveis separadamente.

| Comando | Consulta |
| --- | --- |
| `status` | Membros e diagnósticos de validade |
| `functions --name NOME` | Declarações, posições, visibilidade e IDs |
| `uses --name NOME` | Chamadas e referências de função para o símbolo nativo |
| `incoming --id ID` | Inversa de alvo local ou candidato no recorte |
| `outgoing --id ID` | Operações originadas da rotina observada |
| `impact --unit ARQUIVO` | Dependência local, possíveis consumidores de símbolos públicos, busca de include e evidência de build |
| `messages --name NOME` | Seletores observados no gerador, com origem quando capturada |
| `classes --name NOME` | Construção candidata ou registro compilado e referência do método |
| `evidence --unit PRG --details` | Grafo de origem, lacunas e proveniência da geração |
| `builds --id ID --details` | Contexto, produtos, provas e revalidação de entradas |

Para consultar variáveis, capturas, escopos e posições locais, use
`python3 -B "$lab/live.py" "$area" --help` na mesma área. O manifesto
aceita `defaults` e overrides por membro de `includes`, `defines` e
`mode`. Caminhos relativos partem do diretório do JSON. Nomes de
unidade passados à CLI resolvem a partir do cwd do comando.

A bateria completa executa os controles em duas áreas limpas e verifica o
inventário. Para obter os dados e medições, execute
`experiments/upstream-intelligence/19-project-intelligence/reproduce.sh --evidence`.
O relatório e as evidências versionadas descrevem o recorte medido.
