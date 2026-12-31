# Navegar em uma construção hbmk2

> Experiência histórica sem certificação S3. Para o produto atual use o [guia de eventos](NATIVE-EVIDENCE.md) em estado separado.

HBCI 0.16.2, ABI 16, hbci.product-provider 2 com --all-units.
O modo [--unit](PRODUCT-PROVIDER.md) conserva o formato 1.
Use Linux x86-64, Core compilado, [instalador](INSTALL.md), GCC,
Clang, GNU ld, nm, ar e readelf. Confira o instalador e o runtime
contra 4c442d5b5ea96a848469bc2c0d08bb9166546660 de origem confiável.
Use diretório privado e ferramentas, bibliotecas, fontes e receitas
estáveis e revisados. build-product executa ferramentas reais. Não
execute com projetos desconhecidos. O exemplo compila o cliente e
nunca inicia o programa analisado.

## Exemplo em bash sem o laboratório

Na raiz, dentro de `unshare -Urn bash`, execute o bloco inteiro.
Para um projeto próprio troque a criação dos fontes pelo diretório
revisado, o HBP e a coordenada inicial em bytes a partir de 1.

```bash
set -eu
umask 077
D=$(mktemp -d /tmp/navegar.XXXXXXXX)
export HOME=$D TMPDIR=$D
H=$PWD/experiments/upstream-intelligence/hbci
hb=$PWD/bin/linux/gcc/hbmk2
python3 -B "$H/install.py" install --prefix "$D/p" --compiler-source . --reference "$D/ref"
python3 -B "$H/install.py" verify --prefix "$D/p" --reference "$D/ref"
h=$D/p/bin/hbci
mkdir "$D/app"
cd "$D/app"
printf 'FUNCTION Main()\n   RETURN Ponte()\n' >inicio.prg
printf 'FUNCTION Ponte()\n   RETURN Ilha()\n' >meio.prg
printf 'FUNCTION Ilha()\n   RETURN 1\n' >fim.prg
printf '%s\n' inicio.prg meio.prg fim.prg >app.hbp
q=("$h" --project "$PWD" --state-dir "$D/state" --profile local)
"${q[@]}" init --hbp app.hbp --hbmk2 "$hb"
"${q[@]}" index
"${q[@]}" build-product --all-units >"$D/link"
b=$(python3 -c 'import sys,json; print(json.load(sys.stdin)["build"])' <"$D/link")
ask=("${q[@]}" product-provider --build "$b")
"${ask[@]}" --at inicio.prg 2 11 >"$D/first"
pick() {
    python3 - "$b" "$1" "$2" <<'PY'
import json, sys
b, path, field = sys.argv[1:]
p = json.load(open(path))
if (p.get("schema"), p.get("version"), p.get("state"), p.get("build")) != (
        "hbci.product-provider", 2, "current", b):
    sys.exit("Confira instalação, construção e entradas")
r, = p["rows"]
if r["kind"] != "call" or r["decision"] != "link-proven" or not r["provider_source"]:
    sys.exit(str(r["first_missing"]))
print((r["provider_source"] if field == "body" else r)["id"])
PY
}
scope=$(pick "$D/first" body)
"${ask[@]}" --id "$scope" >"$D/body"
next=$(pick "$D/body" site)
"${ask[@]}" --id "$next" >"$D/second"
pick "$D/second" body
"${q[@]}" builds --id "$b" --details >"$D/details"
"$hb" "$D/p/lib/hbci/current/product-client.prg" -run- -gtstd -o"$D/client"
client=("$D/client" "$h" "$PWD" "$D/state" local "$b")
"${client[@]}" inicio.prg 2 11 >"$D/h1"
"${client[@]}" "$scope" >"$D/h2"
"${client[@]}" "$next" >"$D/h3"
cmp "$D/first" "$D/h1"
cmp "$D/body" "$D/h2"
cmp "$D/second" "$D/h3"
echo "$D"
```

Abra first e second. provider_source.position deve indicar meio.prg
e fim.prg em 1:10. O cliente Harbour instalado usa hb_processRun e
devolve JSON e status. Confira ambos. O exemplo exige exatamente uma
linha por página. Se houver várias, inspecione cada site e kind,
escolha o id apropriado e repita. O id da definição lista ocorrências
diretamente no escopo, inclusive referências e chamadas sem seleção.
Um bloco tem proprietário próprio. Nenhuma travessia automática.
Confira generation, session e emission_scope.id com a definição.
owner_id registra a criação da expressão. Um bloco pode ter emissão
própria, com parent e id consultável. Sem emissão única não há
atribuição direta no corpo. IDs locais
em expression e candidates pertencem ao índice e não selecionam um
provedor. Somente id da linha ou de provider_source serve aqui.

## Limites operacionais

O perfil deve produzir um HBP na raiz, PRGs de nomes de saída distintos,
uma invocação Harbour e uma fase GCC direta com opções comuns verificadas.
O hbmk2 recebe -rebuild, -run-, -autohbm-, -L do projeto, diretório
privado e flags de observação. O recibo descreve essa invocação.
Se a coleta falhar, nenhum build novo fica disponível. Use builds para
inspeção histórica. Não recupere o último ID implicitamente.

Exija página corrente e prova em cada salto. Em stale ou erro descarte
a resposta, confira as entradas, execute update e repita desde
build-product. Uma entrada alterada pode invalidar a construção inteira.
Em unknown ou provider_source nulo leia first_missing. product_selection
pode comprovar apenas objeto ou membro. F não invoca. coverage continua
partial mesmo com as unidades aceitas. Sem garantia de execução, despacho,
argumentos entre unidades ou edição. Para voltar use o prefixo e estado
separados da versão anterior. Guarde a referência externa de cada instalação.
