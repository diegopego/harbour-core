# Caminhos intraprocedurais em HBCI 0.19.0

Na raiz de um checkout estável e confiável, use os
[pré-requisitos de S3](NATIVE-EVIDENCE.md) e unshare. O exemplo
HBP requer o hbmk2 do Core já compilado. Revise as receitas antes.
Conserve a referência fora do prefixo, protegida. Use um prefixo novo.

```bash
set -euo pipefail
umask 077
E=experiments/upstream-intelligence
H=$E/hbci
P=66b12ade04d1bb9c5cb6859acf31632c4a83d8bd
git diff --exit-code "$P" HEAD -- "$H/install.py" "$H/hbci_runtime"
bash "$H/regression.sh" check
d=$(mktemp -d /tmp/flow.XXXXXXXX)
export TMPDIR=$d
unshare -Urn python3 -B "$H/install.py" install --compiler-source . --prefix "$d/p" --reference "$d/ref"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
cli=$d/p/bin/hbci
pkg=$d/p/lib/hbci/current
u=utils/hbtest/hbtest.prg
h=utils/hbtest/hbtest.hbp
b=src/rtl/browse.prg
unshare -Urn "$cli" flow "$u" --include include --hbp "$h" --at 140
unshare -Urn "$cli" flow "$u" --include include --hbp "$h" --at 147 --ancestors
unshare -Urn "$cli" flow "$b" --include include --at 375 | tee "$d/page"
id=$(python3 -c 'import json,sys;print(json.load(sys.stdin)["rows"][0]["blocks"][0]["successors"][2]["id"])' <"$d/page")
unshare -Urn "$cli" flow "$b" --include include --id "$id" --details
hb=$PWD/bin/linux/gcc/hbmk2
(cd "$d" && unshare -Urn "$hb" "$pkg/flow-client.prg" -gtstd -autohbm- -run- -o"$d/client")
unshare -Urn "$d/client" "$cli" "$u" include --at 140 "$h"
unshare -Urn "$d/client" "$cli" "$b" include --id "$id"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
```

O exemplo Harbour repassa JSON e status. Para percorrer, repita a
mesma receita e copie o ID opaco do predecessor ou sucessor. A CLI
aceita também --all, --details para os pontos internos e --ancestors
para o fecho inverso, incluindo o próprio bloco. A ordem de visita
não representa uma sequência executada. Sem HBP usa a invocação
individual fixa de [CRITERIA](../native-control-flow/CRITERIA.md).
Com HBP usa o evento de plano S3 e recompila a unidade selecionada.
Não usa índice, cache, link nem aplicativo. O rótulo --profile
participa da identidade e não altera opções do compilador.

## Contrato hbci.flow versão 1

* generation identifica a coleta reproduzível. scope e id são strings
  opacas. Só reutilize na mesma geração. Verifique status zero, versão,
  origem, cobertura e cardinalidade. Uma linha do compilador pode ter
  zero ou várias ocorrências, inclusive em CH. Confira pp_module
  e line juntos. compiler_line é o contexto ao entrar na otimização.
  Sem marca, consulte por ID. Um ID desconhecido dá status 3.
* rows contém escopos de emissão. entry e exits são IDs de blocos.
  block identifica buffer anônimo, module a marca de declaração de
  arquivo. Nomes são rótulos. Cada relação inclui handler, pc da
  proposta, ordinal local a partir de zero, request e target em bytes
  do mesmo buffer. No predecessor, id identifica a origem da relação.
  No sucessor, identifica o destino. start e end são PCs inicial
  e final do bloco. Os pontos internos preservam os pedidos brutos.
* edges conta relações entre blocos com multiplicidade. decisions
  conta blocos com mais de um sucessor projetado. boundaries retém
  cortes, inclusive em outros pontos do escopo. Nenhuma proposta
  excepcional bruta vale como sucessor normal. first_missing sinaliza
  a primeira limitação da seleção, gaps enumera limites gerais.
  A cobertura é parcial mesmo com todos os destinos locais presentes.
* Reconsultar depois de mudar entrada, CH, perfil, receita, otimização,
  prefixo ou ABI. A compilação pode recusar um caso sem produto ou
  evidência íntegra. Reversão por troca de prefixo e referência para
  o par anterior, sem importar IDs. SQLite e clientes S3/S4 inalterados.

## Transporte decimal de S4

Após a [consulta singular v4](ARCHIVE-EVIDENCE.md), usando esta
versão do pacote, preserve a página original em bytes. Use os mesmos
argumentos de product_guard e o ID do build comprovado. Exemplo para
o sítio de OutStd, com root, state e build da construção S4.

```bash
args=("$root" "$state" core "$build" hbtest.prg 111 4)
python3 -B "$pkg/archive_wire.py" pack "${args[@]}" <page.json >safe.json
node -e 'process.stdout.write(JSON.stringify(JSON.parse(require("fs").readFileSync(0,"utf8"))))' <safe.json |
  python3 -B "$pkg/archive_wire.py" unpack "${args[@]}" |
  python3 -B "$pkg/product_guard.py" "${args[@]}"
```

archive-decimal/1 envolve page e converte somente member.tag e
anchor.size da seleção e dos candidatos em strings decimais canônicas.
pack e unpack repetem a consulta confiável. Exigir sucesso do pipeline
inteiro. Não corrigir prova arredondada por conversão posterior.
Outros campos e contratos não têm garantia geral de precisão em Number.
