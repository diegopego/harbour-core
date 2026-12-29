# Consultar uma expressão · HBCI 0.12.0

Use Linux x86-64, Python 3.12, GCC, Bison, Git e patch. A prévia também
usa bwrap com namespaces de usuário disponíveis. A partir da raiz do
checkout, instale em prefixo privado e crie um estado fora do projeto.
A instalação monta o frontend a partir dos fontes oficiais fixados.
Use outro prefixo e outro estado para conservar uma versão anterior.

```bash
core=$PWD
area=$(mktemp -d /tmp/hbci.XXXXXXXX)
prefix=$area/prefix
python3 -B experiments/upstream-intelligence/hbci/install.py install \
  --compiler-source "$core" --prefix "$prefix"
cli=$prefix/bin/hbci
state=$area/state
profile=review
```

Para experimentar com um programa novo, substitua o bloco seguinte por
`project` absoluto, `unit` relativo, linha e coluna do identificador.
Ambas as coordenadas começam em 1. Conte a coluna em bytes.

```bash
project=$area/demo
mkdir "$project"
unit=sample.prg
printf 'FUNCTION Example( n )\n   RETURN Chr( 65 ) + Chr( n )\n' > "$project/$unit"
line=2
column=11
```

Escolha os includes e defines da receita com `-I` e `-D` no init.
Repita `--file` para consultar outras unidades no mesmo perfil.
Use `update` depois de uma edição. Reindexe ao trocar a ABI.

```bash
cmd=("$cli" --project "$project" --state-dir "$state" --profile "$profile")
"${cmd[@]}" init --mode 0 --file "$unit"
"${cmd[@]}" index
"${cmd[@]}" expression-origin --at "$unit" "$line" "$column" | tee "$area/result.json"
```

Com uma única linha de resultado, consulte novamente pela identidade
opaca. Se houver alternativas, examine a unidade e a receita de cada uma.

```bash
id=$(python3 -c 'import json,sys; row,=json.load(open(sys.argv[1]))["rows"]; print(row["id"])' "$area/result.json")
"${cmd[@]}" expression-origin --id "$id" --details
```

O cliente de processo usa o hbmk2 do Core já construído. Apenas o cliente
é executado. A consulta não compila nem roda a aplicação.

```bash
( cd "$area" && "$core/bin/linux/gcc/hbmk2" \
  "$prefix/lib/hbci/current/expression-client.prg" -gtcgi -quiet -oreader )
"$area/reader" "$cli" "$project" "$state" "$profile" "$unit" "$line" "$column"
```

## Leitura

- Confira `state`, `profile`, `snapshot` e `resolution`. Uma posição
  sem expressão física observada retorna `unknown`. Uma posição repetida
  pode retornar `ambiguous`. Um estado obsoleto requer atualização.
- `site` identifica o token físico. Intervalos em bytes começam em zero
  e excluem o fim. `expanded` é a grafia entregue pelo frontend.
  `origin` referencia a trilha do PP em `origins` com `--details`.
  Expansões sem posição física direta podem não ser selecionáveis.
- `steps` conserva estados observados do mesmo ID. `type` é o código de
  nó e `description` a descrição do compilador, por vezes vazia. Não
  indicam tipo inferido. `literal` traz bytes hexadecimais para resultados
  String de até 64 bytes. `peer`, `owner_id`, declarações de `bindings`
  e símbolos de `selections` são locais à sessão. Só reutilize o campo
  `id` completo na mesma geração.
- `decision` distingue redução, seleção, vínculo, mensagem e descarte.
  `retired` marca fim de vida. `first_missing` indica o primeiro limite
  do percurso. A emissão de um símbolo não atesta despacho ou execução.
  O acesso A identifica referência, sem inferir seus efeitos.

Para revisar uma alteração use [rename-preview](RENAME-PREVIEW.md)
na coordenada da declaração. Só é suportado o perfil direto de um PRG.
Volte à instalação anterior usando seu executável com o estado correspondente.
