# Quem forneceu esta chamada no link?

> Experiência histórica sem certificação S3. Para o produto atual use o [guia de eventos](NATIVE-EVIDENCE.md) em estado separado.

HBCI 0.16.1, ABI 16, hbci.product-provider versão 1. Use somente uma
receita, diretório, ferramentas, bibliotecas e estado confiáveis, revistos
e estáveis. A ação explícita build-product invoca o hbmk2 real com
-run-, -autohbm-, -rebuild, -L do projeto e diretório novo. É uma
construção com capacidade de executar ferramentas. Não é uma sandbox.
Não use com projetos desconhecidos. Indexar continua separado de construir.

## Exemplo completo sem laboratório

Na raiz do checkout confiável com Core já construído e dependências
de [INSTALL](INSTALL.md), Linux x86-64, GCC, Clang, GNU ld, readelf,
nm e ar. Confira os bytes do instalador e runtime contra o produto
062f4469a0391898e813682958157cefd865b0a7. Execute em bash privado sem
rede (por exemplo, entre com `unshare -Urn bash`).

```bash
set -eu
umask 077
D=$(mktemp -d /tmp/provider.XXXXXXXX)
export HOME=$D TMPDIR=$D
H=$PWD/experiments/upstream-intelligence/hbci
hb=$PWD/bin/linux/gcc/hbmk2
python3 -B "$H/install.py" install --prefix "$D/p" --compiler-source . --reference "$D/ref"
python3 -B "$H/install.py" verify --prefix "$D/p" --reference "$D/ref"
h=$D/p/bin/hbci
mkdir "$D/app"
cd "$D/app"
printf 'FUNCTION Main()\n   RETURN Vega( 5 )\n' >start.prg
printf 'start.prg\nroute.hbc\n' >start.hbp
for n in 1 2; do
    printf 'FUNCTION Vega( x )\n   RETURN x + %s\n' "$n" >star.prg
    "$hb" -quiet -run- -hblib "-osky$n" star.prg
done
echo 'libs=sky2 sky1' >route.hbc
q=("$h" --project "$PWD" --state-dir "$D/state" --profile sky)
"${q[@]}" init --hbp start.hbp --hbmk2 "$hb"
"${q[@]}" index
"${q[@]}" build-product --unit start.prg >"$D/link"
b=$(python3 -c 'import sys,json; print(json.load(sys.stdin)["build"])' <"$D/link")
"${q[@]}" product-provider --build "$b" --at start.prg 2 11 >"$D/page"
id=$(python3 - "$D/page" "$b" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]))
assert (p["schema"],p["version"],p["state"],p["build"]) == ("hbci.product-provider",1,"current",sys.argv[2])
r,=p["rows"]
assert r["decision"]=="link-proven" and r["product_selection"]["member"]=="star.o"
print(r["id"])
PY
)
"${q[@]}" product-provider --build "$b" --id "$id"
"${q[@]}" builds --id "$b" --details
"$hb" "$D/p/lib/hbci/current/product-client.prg" -run- -gtstd -o"$D/client"
"$D/client" "$h" "$PWD" "$D/state" sky "$b" start.prg 2 11
"$D/client" "$h" "$PWD" "$D/state" sky "$b" "$id"
echo 'libs=sky1 sky2' >route.hbc
"${q[@]}" product-provider --build "$b" --id "$id"
"${q[@]}" update
"${q[@]}" build-product --unit start.prg
```

Espera-se libsky2.a(star.o) antes da troca. O cliente Harbour repassa
JSON e código de saída. A consulta antiga passa a stale. Repita a partir
da leitura do novo build, recolhendo o ID pela posição, para observar
libsky1.a(star.o). O exemplo recompila duas bibliotecas primeiro. Os
bytes de star.prg restantes no disco não dão origem física à primeira.

## Leitura

* Sempre indique o build. Cada coleta focaliza uma unidade e cria outro
  executável. builds --details expõe recibo, argv, comandos, mapa, trace,
  layout e hashes. A listagem é histórica. Consulte product-provider
  para validar entradas e geração no perfil atual.
* Exija saída zero, esquema conhecido, current, uma linha e link-proven.
  O ID de expressão é o de call-relations. As posições usam bytes desde
  1. Várias linhas exigem desambiguação. candidates são hipóteses do
  índice, local_archive_offers são ofertas nm em lib*.a da raiz, inclusive
  fora da receita. provider é o campo local herdado. A prova externa está
  exclusivamente em product_selection. Consulte entry.relocation,
  consumer, product, trace e map. first_missing na linha indica o limite.
  Sem linha, confira o diagnóstico da página. Não há paginação aqui.
* unknown inclui F sem chamada e ausência de prova estática inclusive
  importação dinâmica. stale ou erro exige conferir entradas, atualizar
  índice e reconstruir. Mudanças em archives da raiz podem invalidar até
  produtos que não os usaram. current se refere às entradas registradas
  do produto indicado, sem prever a próxima busca do linker.
* Suporte demonstrado em HBP na raiz com PRGs, caminhos simples, HBC
  local, uma invocação Harbour e fases GCC diretas. Sem expansão para
  Make, outros formatos, LTO, símbolos fracos como prova de destino ou
  ligação dinâmica. Sem prova de origem do provedor, escrita de classe,
  despacho, execução ou fluxo. Reverter com prefixo e estado separados
  da versão anterior. Não transportar evidência entre instalações.
