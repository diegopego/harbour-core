# Qual membro forneceu esta chamada?

HBCI 0.18.0, ABI 16. Use Bash na raiz de um checkout confiável
com o Core compilado. Valem os [pré-requisitos S3](NATIVE-EVIDENCE.md)
mais Bubblewrap em /usr/bin/bwrap, namespaces de usuário e de
montagem disponíveis, Python com inteiros exatos e espaço privado em
/tmp. Para o cliente, use também unshare com isolamento de rede.
A instalação exige os fontes da revisão oficial e o hbmk2 do checkout.
Revise HBP, fontes, bibliotecas e ferramentas antes de começar. Este
procedimento executa o build real. Não executa o aplicativo.

Obtenha o SHA do produto e a referência do instalador por canal
confiável. Proteja a referência fora do prefixo. Use um estado novo,
mesmo em caso de atualização do pacote. Não importar recibos antigos.
O cliente abaixo é o [programa Harbour instalado](hbci_runtime/product-client.prg).
Ele chama a CLI por hb_processRun e transporta JSON e status.

```bash
set -euo pipefail
umask 077
H=experiments/upstream-intelligence/hbci
P=23e79d562ff8f860ce9bf35bc7ea6121e49aec57
git diff --exit-code "$P" -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
d=$(mktemp -d /tmp/hbci-member.XXXXXXXX)
export TMPDIR=$d
echo "$d"
verify() {
    python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
}
python3 -B "$H/install.py" install --compiler-source . --prefix "$d/p" --reference "$d/ref"
verify
cli=$d/p/bin/hbci
pkg=$d/p/lib/hbci/current
root=$PWD/utils/hbtest
state=$d/state
hb=$PWD/bin/linux/gcc/hbmk2
q=("$cli" --project "$root" --state-dir "$state" --profile core)
"${q[@]}" init --native-evidence --hbp hbtest.hbp --hbmk2 "$hb"
"${q[@]}" index
"${q[@]}" build-product --all-units --archive libhbrtl.a >"$d/build"
build=$(python3 -c 'import json,sys;print(json.load(sys.stdin)["build"])' <"$d/build")
query=("${q[@]}" product-provider --build "$build")
pos=(hbtest.prg 111 4)
"${query[@]}" --at "${pos[@]}" >"$d/point"
guard=(python3 -B "$pkg/product_guard.py" "$root" "$state" core "$build")
site=$("${guard[@]}" "${pos[@]}" <"$d/point")
"${query[@]}" --id "$site" >"$d/site"
"${guard[@]}" "$site" <"$d/site"
python3 - "$d/site" <<'PY'
import sys, json
page = json.load(open(sys.argv[1]))
assert page['version'] == 4 and page['origin'] == 'hbmk2_archive_v4'
s = page['rows'][0]['product_selection']
assert s['kind'] == 'archive'
print(s['symbol'], s['archive']['path'], s['member']['name'], s['member']['offset'])
PY
"${q[@]}" builds --id "$build" --details >"$d/receipt"
"$hb" "$pkg/product-client.prg" -gtstd -autohbm- -run- "-o$d/client"
call=(unshare -Urn "$d/client" "$cli" "$root" "$state" core "$build")
"${call[@]}" "${pos[@]}" >"$d/client-point"
"${call[@]}" "$site" >"$d/client-site"
cmp "$d/point" "$d/client-point"
cmp "$d/site" "$d/client-site"
"${guard[@]}" "$site" <"$d/client-site"
verify
```

A posição usa linha e coluna em bytes, com base 1. A guarda exige
uma página atual singular e repete a consulta no pacote. O ID é da
ocorrência naquele build. O exemplo retorna HB_FUN_OUTSTD,
libhbrtl.a, console.o e o offset do cabeçalho ar. Para consultar
LOWER use 126 14. Para o segundo HBP use nova área, raiz tests/hbpp,
hbpptest.hbp, --archive libhbpp.a e hbpptest.prg 18 9.

## Como interpretar o resultado

* Sem --archive a prova direta segue [S3](NATIVE-EVIDENCE.md), v3.
  Com a opção, a resposta é hbci.product-provider v4, origem
  hbmk2_archive_v4. Repetir --archive para observar outras bibliotecas
  já usadas pela receita. A opção não acrescenta uma biblioteca ao
  projeto. Se uma das solicitadas faltar no depfile, a construção
  observada falha. Não há tentativa automática de outro método.
* archive_candidates enumera definições observáveis no subconjunto
  marcado. Lista vazia não prova ausência. extracted igual a true
  indica contribuição da seção na ligação. null preserva a incerteza.
  Exigir decision igual a link-proven e product_selection.kind igual
  a archive para afirmar o membro. Só em v4, para o produto observado.
  Um objeto direto mantém os campos do S3. Verificar a versão e a
  origem mesmo com a guarda, que também aceita a resposta direta.
* archive.path identifica o caminho resolvido sob montagem, sha256
  identifica o original e copy e marked identificam a cópia efetiva.
  member inclui nome, offset do cabeçalho, hashes e tag. anchor é a
  contribuição. definition é a função no membro. entry.relative
  registra o ponteiro do consumidor e entry.final a definição no PIE.
  O tamanho da marca local é um identificador artificial, nunca uma
  extensão de código. Não usar leitores JSON que arredondem inteiros.
* O primeiro elo ausente aparece em first_missing. provider-source
  significa que o link está provado e a declaração física continua
  ausente. installation, dispatch e execução não foram observados.
  Ausência da marca pode manter o slot sem fornecedor. Se houve
  alteração de entrada ou recibo, rejeitar a construção inteira.
* Preserve a pasta do produto com o estado, SQLite 201, estado 2.
  builds --details permite inspeção histórica. receipt.json contém
  a cópia comparada na consulta. Alterações pedem update, novo
  build-product e novos IDs. Se o projeto ou perfil mudar, reinicie
  em estado novo. Reconfira a referência externa antes de automatizar.
  Nunca execute nem distribua o binário instrumentado. Para reverter
  basta deixar de usar o prefixo e estado privados. Nenhum archive
  original foi gravado. Para retornar ao S3 use prefixo e estado
  próprios na base 78242395c5f0ec7f0cb2bbe4654cc3c7418ae86b.

Consulte [escopo e riscos](../s4-archive-evidence/INVENTORY.md)
e [resultados](../s4-archive-evidence/REPORT.md).
