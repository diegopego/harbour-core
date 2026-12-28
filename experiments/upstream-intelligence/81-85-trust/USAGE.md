# CLI · autorização de fronteira

A ABI 10 continua disponível pelos guias [instalação](../hbci/INSTALL.md) e
[adoção](../hbci/ADOPTION.md). O executável abaixo é opcional e externo.
Use um snapshot privado das fixtures. O manifesto precisa ser vinculado
explicitamente ao arquivo físico antes da primeira consulta.

```bash
lab="$PWD/experiments/upstream-intelligence/81-85-trust"
area=$(mktemp -d /tmp/hbci-trust-demo.XXXXXXXX)
cp -R "$lab/fixtures" "$area/"
install -Dm755 "$lab/trust" "$area/bin/hbci-trust"
"$area/bin/hbci-trust" --bind "$area" "$lab/manifest.json" >"$area/bound.json"
cp "$lab/request.json" "$area/direct.json"
python3 - "$area" <<'PY'
import json, sys
from pathlib import Path
area = Path(sys.argv[1])
query = json.loads((area / "direct.json").read_text())
query["origin"] = "macro"
(area / "macro.json").write_text(json.dumps(query))
PY
"$area/bin/hbci-trust" "$area" "$area/bound.json" "$area/direct.json"
"$area/bin/hbci-trust" "$area" "$area/bound.json" "$area/macro.json"
```

A consulta física recebe `granted`. A macro recebe
`origin-not-authorized`. Ambas retornam `certified: false`.
Inclua `consumer: "consumer"` no JSON para consultar arestas declaradas.
Use `inventory: true` para listar concessões e registros declarados.
Inclua `changed: "grant-81"` para obter impacto pelo inventário.
A latência de processo e tamanhos das respostas estão em
[results/sessions.json](results/sessions.json).

O manifesto vinculado é descartável. Apague a área temporária que você criou
quando concluir. Use [reproduce.sh](reproduce.sh) para testar também o
cliente Harbour, as variantes de link e as sessões sintéticas isoladas.
