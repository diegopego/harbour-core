# HBCI 0.13.0 · Consultar chamadas

No Linux x86-64, com Python 3.12, Git, patch, GCC, Bison e o Core
construído, comece na raiz do checkout. Use dois diretórios privados,
fora do projeto. A instalação constrói um compilador de referência e
outro observado. O build distribuído continua intacto.

```bash
core=$PWD
area=$(mktemp -d /tmp/hbci.XXXXXXXX)
prefix=$area/prefix
state=$area/state
python3 -B experiments/upstream-intelligence/hbci/install.py install \
  --compiler-source "$core" --prefix "$prefix"
cli=$prefix/bin/hbci
"$cli" version
```

Para experimentar, crie um projeto temporário. Para usar seu PRG, substitua
este bloco pelos valores de project (absoluto), unit (relativo), line e
column. Indique o identificador da chamada. A contagem começa em 1 e a
coluna é em bytes.

```bash
project=$area/app
mkdir "$project"
unit=sample.prg
cat >"$project/$unit" <<'PRG'
PROCEDURE Main()
   LOCAL seed := 7
   LOCAL result := OuterCall( seed )
   ? result
   RETURN

STATIC FUNCTION OuterCall( input )
   LOCAL saved := InnerCall( input )
   RETURN saved

STATIC FUNCTION InnerCall( item )
   RETURN item + 3
PRG
line=3
column=20
```

## CLI

```bash
profile=review
cmd=("$cli" --project "$project" --state-dir "$state" --profile "$profile")
"${cmd[@]}" init --mode 0 --file "$unit"
"${cmd[@]}" index --details
"${cmd[@]}" call-relations --at "$unit" "$line" "$column" | tee "$area/row.json"
id=$(python3 -c 'import json,sys; r,=json.load(open(sys.argv[1]))["rows"]; print(r["id"])' "$area/row.json")
"${cmd[@]}" expression-origin --id "$id"
"${cmd[@]}" call-relations --id "$id" --details
```

Para a segunda chamada do exemplo use 8 e 19. A extração automática do
ID pressupõe uma só resposta. Havendo alternativas, verifique unidade e
receita de cada linha. Use o ID de expressão, também devolvido por
expression-origin. Os IDs de callees pertencem a outro domínio.

Acrescente -I e -D no init conforme o projeto. Para mais unidades repita
--file. Para um HBP revisado use outro perfil e a receita oficial.

```bash
hbp=app.hbp
hcmd=("$cli" --project "$project" --state-dir "$state" --profile build)
"${hcmd[@]}" init --hbp "$hbp" --hbmk2 "$core/bin/linux/gcc/hbmk2" --harbour-include "$core/include"
"${hcmd[@]}" index --details
"${hcmd[@]}" call-relations --at "$unit" "$line" "$column"
```

A captura de plano usa traceonly e replay do compilador. Nem o índice
nem a consulta executam o PRG. Se o estado ficar stale, use
`"${cmd[@]}" update` e consulte a posição outra vez. Para trocar a
receita, repita init com --replace antes do update. Use índice novo ao
trocar a ABI. Para voltar, selecione o prefixo anterior com seu estado.

## Programa Harbour

Compile o cliente de processo distribuído. Ele repassa JSON e o status
da CLI. Os dois caminhos compartilham a mesma implementação.

```bash
( cd "$area" && "$core/bin/linux/gcc/hbmk2" \
  "$prefix/lib/hbci/current/call-client.prg" -gtcgi -quiet -oreader )
"$area/reader" "$cli" "$project" "$state" "$profile" "$unit" "$line" "$column"
"$area/reader" "$cli" "$project" "$state" "$profile" "$id"
```

## Como ler

* Confira state, snapshot, generation, session, unit e recipe. Use IDs
  completos dentro da geração. Token, origin, slot e owner_id são locais.
  Em site, start inclui o primeiro byte e end exclui o último. A âncora
  de uma expressão não delimita o texto inteiro. expanded traz a grafia
  entregue ao frontend. Uma expansão pode ter site nulo. --details inclui
  o grafo de origens da unidade e a invocação.
* provider é a associação feita pelo compilador. candidates são opções
  do catálogo. product_selection permanece nulo. kind distingue uma
  referência de função. decision registra também redução e descarte.
* inputs descreve a lista que o construtor conservou. Pode haver um
  marcador de omissão para lista vazia. emissions mostra a contagem real
  do compilador e o uso result ou discard. arguments contém apenas filhos
  identificados. Veja expression.bindings para a declaração de cada uso.
  formal requer o mesmo filho na emissão e um parâmetro local comprovado
  no quadro fixo de uma STATIC. Um campo nulo mantém a lacuna.
* returns reúne os RETURN explícitos com expressão reconhecida. consumers
  liga o resultado à atribuição, argumento, soma observada ou RETURN.
  receivers mostra o lado que recebe a atribuição. A lista
  same_declaration_uses reúne ocorrências ligadas à mesma declaração.
  Nenhuma dessas listas garante execução, ordem dinâmica ou qual escrita
  chegou à leitura. first_missing discrimina os limites. type_code designa
  uma categoria de nó do frontend. Não há inferência de tipos.

## S1 · Consumo estrutural em 0.14.0

ABI 15, extensão aditiva. A presença em arguments conserva o sentido
anterior. Verifique push_confirmed, formal e association para cada
argumento e provider para o destino. first_missing separa arguments,
push, formal, destination, consumer, receiver, returns, execution e value.
assigned identifica o pai mesmo sem receiver. result_use pode indicar
discard. Uma function-reference continua com no-invocation. returns é
sintático. same_declaration_uses só compartilha a declaração.

Pergunta para Codex — nesta posição, quais argumentos têm formal
atestado e qual o primeiro elo ausente até o receptor e o retorno?
Mostre separadamente os candidatos e a execução.

```bash
set -o pipefail
"$PREFIX/bin/hbci" --project "$PROJECT" --profile "$PROFILE" --state-dir "$STATE" \
  call-relations --at "$UNIT" "$LINE" "$COLUMN" |
  python3 -B "$PREFIX/lib/hbci/current/guard.py"
```

A mesma guarda aceita a saída do cliente Harbour call-client.prg.
Ela imprime um ID só no recorte de chamada com argumentos, associação
atestada, retorno sintático e consumo ou descarte. Recusa inclusive
stale, unknown e referências. Para prévia confira decision e o diagnóstico
integral. Saída 0 da CLI isolada não garante resposta utilizável.

## S2 · Contrato call-relations/2 em 0.15.0

A pergunta e o pipeline acima valem para o novo produtor. Para conferir
também o transporte Harbour, compile o reader como acima e use
`./reader "$PREFIX/bin/hbci" "$PROJECT" "$STATE" "$PROFILE" "$UNIT" "$LINE" "$COLUMN" | python3 -B "$PREFIX/lib/hbci/current/guard.py"`
com pipefail. Em automação só use stdout após sucesso do pipeline.
Exemplo instalado reproduzido em ../s2-integrity/challenge.py.

ABI 15 mantida. A consulta acrescenta contract e checksum, consumer_links
projetados das arestas nativas, token do argumento e parameter_slots do
quadro fixo. O ID aceito exige também push_confirmed e associação. Slots
isolados não autorizam associação. S1 ainda lê os campos anteriores, mas
sua guarda não é segura. Atualize consumidor e produtor juntos, refaça
a coleta e rejeite a ausência de versão. O leitor PRG transporta JSON,
a decisão comum continua em guard.py. Para recusa, consulte o JSON
original, inclusive first_missing e diagnósticos.

A guarda aceita exatamente uma chamada observada com argumentos no
recorte S1 e distingue os seis papéis de consumo ou descarte. Confere
os elos estruturais, sem atestar metadados auxiliares, origem física,
vínculos internos ou fluxo. O checksum SHA-256 da página sem checksum
(json.dumps com sort_keys=True) detecta perda acidental. Quem controla
a página pode recalculá-lo. Nem este valor nem o contrato autenticam
o produtor. Reconsultar o produtor confiável com projeto, fonte, perfil,
geração e recibo em caso de dúvida. O código zero da CLI mantém seu sentido.
