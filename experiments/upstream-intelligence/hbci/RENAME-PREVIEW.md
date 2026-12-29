# Prévia experimental de renomeação · HBCI 0.12.0

Em Linux x86-64 use os [pré-requisitos de construção](INSTALL.md) e
`/usr/bin/bwrap` com namespaces de usuário habilitados. O instalador usa
o Core oficial fixado no checkout e aplica a instrumentação em área privada.
Não precisa dos laboratórios para consultar. Execute a partir da raiz
do checkout e use um diretório de estado fora do projeto.

```bash
core=$PWD
area=$(mktemp -d /tmp/hbci.XXXXXXXX)
prefix=$area/prefix
python3 -B experiments/upstream-intelligence/hbci/install.py install \
  --compiler-source "$core" --prefix "$prefix"
cli=$prefix/bin/hbci
```

Defina `project` como caminho absoluto da raiz do projeto, `unit` como
caminho relativo do PRG, `line` e `column` como linha e coluna inicial
do **identificador da declaração** (base 1, coluna em bytes) e `new`
como o nome proposto. Use uma unidade compilável com receita direta.
Os comandos de preparação criam o perfil e o índice na área privada.
Inclua os argumentos `-I` e `-D` do perfil no `init` se necessário.

```bash
profile=review
state=$area/state
cmd=("$cli" --project "$project" --state-dir "$state" --profile "$profile")
"${cmd[@]}" init --file "$unit" --warnings 1
"${cmd[@]}" index
"${cmd[@]}" symbols --unit "$unit"
"${cmd[@]}" declared-type --at "$unit" "$line" "$column"
"${cmd[@]}" rename-preview --at "$unit" "$line" "$column" --to "$new" > "$area/review.json"
python3 - "$area/review.json" <<'PY'
import json, sys
reply = json.load(open(sys.argv[1]))
if reply["decision"] == "preview":
    sys.stdout.buffer.write(reply["diff"].encode())
else:
    print(reply)
PY
```

Para selecionar por identidade, use o campo `rows[0].id` da declaração
vigente retornada por `declared-type` no mesmo perfil.

```bash
"${cmd[@]}" rename-preview --id "$id" --to "$new"
```

O cliente de processo acompanha o prefixo. Compile apenas o cliente
com o hbmk2 de confiança e execute-o com os mesmos dados.

```bash
( cd "$area" && "$core/bin/linux/gcc/hbmk2" \
    "$prefix/lib/hbci/current/rename-client.prg" -gtcgi -quiet -oclient )
"$area/client" "$cli" "$project" "$state" "$profile" "$unit" "$line" "$column" "$new"
```

O JSON `hbci.rename-preview` v1 só libera `diff` e `changes` em
`decision=preview`. Examine `rows`, `evidence`, `dependencies` e `runs`.
Intervalos são em bytes, iniciam em zero e excluem o extremo final.
Em `evidence`, uma referência aponta respectivamente para os intervalos
do dono e da declaração, seguidos pelo acesso e pelos contadores nativos.
O acesso A indica passagem por referência. `changes` inclui pré-imagem,
SHA-256 e intervalo projetado. O diff é para revisão humana.
A aplicação analisada não é executada.

A recusa pode vir com código 3 e `reason` ou com estado de consulta,
`diagnostics` ou `reasons`. Confira sempre `decision`. Se o perfil
ficou obsoleto, execute `"${cmd[@]}" update` e selecione novamente.
Depois de trocar a ABI use um índice separado ou reindexe explicitamente.
Para voltar, reative o prefixo e o estado anteriores. A ação `rename`
continua bloqueada.

## Como revisar expansões desde a ABI 13

Em uma prévia aceita, `expansions` enumera os disparos na ordem do PP
original. Cada entrada inclui a regra instalada (`rule`), seu gatilho no
PRG (`input`), a origem da constante (`literal`) e os bytes produzidos
(`result`, hexadecimal). As posições físicas contêm caminho, início,
fim e bytes em hexadecimal. Use esses intervalos para revisar a proposta.
O campo `line` indica a linha corrente do compilador e pode avançar além
do gatilho em uma expressão com continuação.

O recorte admite um `#define` com gatilho físico único no PRG e um
literal numérico simples atestado pelo PP, inclusive em CH transitivo.
A regra precisa continuar ativa no ponto de uso. A prévia confronta a
sequência de disparos, origens e valores nas três compilações observadas,
ajustando posições no PRG à variação de comprimento. Cada uma é conferida
com outra compilação pela referência oficial. Nenhum CH é editado.
Em `evidence`, `callee` registra um nome de chamada reconhecido pelo
parser, com o intervalo do dono e os bytes físicos em hexadecimal.

## Limites

- Um PRG físico direto, UTF-8, LF ou CRLF e LF final. Nome novo em
  ASCII gráfico sem espaço como limite de transporte. O frontend decide
  se o intervalo inteiro corresponde a um único identificador.
- Parâmetro formal ou LOCAL com declaração atestada. A unidade toda deve
  fechar a correspondência de identificadores. Chamadas, palavras
  contextuais, capturas, macros, usos com papel desconhecido e reduções
  podem impedir o fechamento. Qualquer descarte observado de IIf bloqueia
  a unidade, inclusive em outra rotina. Uma expansão sem prova bloqueia
  a prévia. Isso inclui origens compostas, substituições por identificador,
  stringização, junções, regras com marcadores e disparos novos.
- O resultado vale para a receita e os bytes revalidados. Alterações em
  strings, comentários, código inativo ou outros perfis ficam fora da
  proposta. Não há garantia geral de comportamento ou aplicação automática.

## ABI 14

A prévia compara também as transições observadas, inclusive nas rotinas
não editadas. Em `transformations` cada item registra intervalo, dono,
decisão, passos e seleções. Um passo traz fase, código do nó, bytes de
literal quando disponíveis e intervalo relacionado. O fechamento adicional
abrange reduções de chamadas para String de até 64 bytes e mensagens com
receptor transformado e vinculado por referência pelo Core. STATIC de
módulo sem inicialização pode participar da comparação como declaração
intacta. Os alvos continuam restritos a parâmetros formais e LOCAL.
Consulte [origem de expressão](EXPRESSION-ORIGIN.md) para investigar cada sítio.
