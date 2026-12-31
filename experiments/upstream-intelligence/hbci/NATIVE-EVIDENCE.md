# Uma chamada entre PRGs no HBP original

HBCI 0.17.0, ABI 16, protocolo de eventos 1, resposta
hbci.product-provider 3. [Limites e resultados](../s3-native-evidence/REPORT.md)
e [autoridade](../s3-native-evidence/INVENTORY.md).

## Pré-requisitos e uso

Linux x86-64, ELF64 LE PIE, GNU GCC e binutils com objcopy e
ld --dependency-file, libelf.so.1, Python 3.10+, SQLite 3.37+, Git,
Bison, patch e Make. Core já compilado em bin/linux/gcc e lib/linux/gcc
com GPM, checkout estável e confiável. O instalador precisa do hbmk2
desse Core para incluir o coordenador privado. Confira a origem de todas
as ferramentas, fontes, bibliotecas e receitas antes de usá-las.
Nenhuma receita desconhecida. Os comandos executam ferramentas reais.

Execute com Bash na raiz do checkout. O programa analisado nunca é iniciado.
Conserve a referência de instalação fora do prefixo, protegida. O SHA
do pacote deve vir de fonte confiável. Cada execução cria uma área nova.

```bash
set -euo pipefail
umask 077
H=experiments/upstream-intelligence/hbci
P=c60de451e96c9f3be2c8a35d7c6fc4bdd0d91b07
git diff --exit-code "$P" -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
d=$(mktemp -d /tmp/hbci-use.XXXXXXXX)
python3 -B "$H/install.py" install --compiler-source . --prefix "$d/p" --reference "$d/ref"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
cli=$d/p/bin/hbci
pkg=$d/p/lib/hbci/current
root=$PWD/utils/hbtest
state=$d/state
hb=$PWD/bin/linux/gcc/hbmk2
q=("$cli" --project "$root" --state-dir "$state" --profile core)
"${q[@]}" init --native-evidence --hbp hbtest.hbp --hbmk2 "$hb"
"${q[@]}" index
"${q[@]}" build-product --all-units >"$d/build"
build=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["build"])' <"$d/build")
query=("${q[@]}" product-provider --build "$build")
"${query[@]}" --at hbtest.prg 147 4 >"$d/point"
guard=(python3 -B "$pkg/product_guard.py" "$root" "$state" core "$build")
site=$("${guard[@]}" hbtest.prg 147 4 <"$d/point")
"${query[@]}" --id "$site" >"$d/site"
"${guard[@]}" "$site" <"$d/site"
scope=$(python3 -c 'import sys,json; print(json.load(sys.stdin)["rows"][0]["provider_source"]["id"])' <"$d/site")
"${query[@]}" --id "$scope" >"$d/body"
python3 -c 'import sys,json; p=json.load(sys.stdin); print(p["observed"])' <"$d/body"
"${q[@]}" builds --id "$build" --details >"$d/receipt"
```

O ID devolvido pela guarda é da ocorrência. Em rows[0], product_selection
identifica objeto e símbolo. provider_source, quando presente, aponta
à declaração. Aqui a definição está em rt_hvm.prg, linha 52, coluna 11.
O ID do escopo dá a lista de sítios com esse dono de emissão. Em cada
linha da lista consulte o ID da expressão para obter uma nova página
singular no mesmo build. Não conclua ordem de execução pela lista.
As consultas de corpo podem ser grandes. A amostra de hbtest trouxe
457 linhas. O comando --unit valida a presença da unidade e coleta o
mesmo conjunto completo. Não existe escolha implícita de build.

## Programa Harbour instalado

O [programa](hbci_runtime/product-client.prg) usa hb_processRun
e preserva o JSON e o código de saída. Use os valores do exemplo
acima e namespace de rede isolado para o cliente.

```bash
"$hb" "$pkg/product-client.prg" -gtstd -autohbm- -run- "-o$d/client"
call=(unshare -Urn "$d/client" "$cli" "$root" "$state" core "$build")
"${call[@]}" hbtest.prg 147 4 >"$d/client-point"
"${call[@]}" "$site" >"$d/client-site"
cmp "$d/point" "$d/client-point"
cmp "$d/site" "$d/client-site"
"${guard[@]}" "$site" <"$d/client-site"
```

## Como recusar e recuperar

* A guarda lê uma página sem --details no stdin, exige o projeto,
  perfil, estado, build e posição ou ID esperados e repete a consulta.
  Saída zero e um ID permitem usar a seleção estática. Exigir também
  provider_source para navegar à declaração. Nenhuma página isolada
  autentica seu produtor. Verificar o prefixo e a referência novamente
  em nova sessão. Não autorizar edição, instalação ou execução.
* Falha de build não cria recibo. Com unknown leia first_missing e
  preserve os fatos disponíveis. Sem seleção, ainda há consultas
  expression-origin e call-relations no perfil. Com stale use update,
  uma nova construção e novos IDs. Nunca junte páginas de construções,
  mesmo com ELF idêntico. Com --snapshot só consultar história nas
  rotas que admitem esse parâmetro.
* O perfil sem --native-evidence preserva planejamento exploratório
  baseado em apresentação do hbmk2. Não usar para certificar composição
  ou link. observe-link foi retirado da CLI operacional. Os ensaios
  antigos de --build em uses, path ou call-graph não são alternativa.
  Para HBC, múltiplas definições, arquivos de resposta, HBX, geração
  com pragma que exija paridade de mensagens e archives, conservar
  as lacunas. HBP simples com uma tarefa integrada, PRGs e C direto
  são o recorte ensaiado.
* Para voltar à experiência anterior conserve seu prefixo e seu estado.
  Use o código da base 3ce0d3c752bbb3dfa94039ce45380ab3e90794b1.
  Estado v1 e banco 200 são incompatíveis. Crie uma área nova para
  estado v2 e banco 201. Não converta recibos e não misture referências.
  Para desligar a observação basta não usar a instalação privada.
