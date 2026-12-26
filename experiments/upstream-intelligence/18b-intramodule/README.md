# Marco 18B — Inteligência intramódulo para Harbour

A CLI experimental compila um PRG, registra decisões do compilador oficial
e consulta uma geração SQLite revalidada. Ela cobre parâmetros, LOCALs,
STATICs, parâmetros de blocos, capturas, funções, procedimentos,
chamadas diretas e referências a funções. Cada resposta informa
a cobertura parcial. Os vínculos físicos são restritos às origens
comprovadas na revisão.

## Primeira consulta

Requer Linux, Python 3.10+, SQLite com suporte a UPSERT, GCC, binutils,
Bison, patch e Git. Execute da raiz do checkout desta revisão.

```bash
(
  set -e
  lab=experiments/upstream-intelligence/18b-intramodule
  area=$(mktemp -d /tmp/hb-up18b.XXXXXXXX)
  trap 'rm -rf -- "$area"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  hb() { python3 -B "$lab/live.py" "$area" "$@"; }
  unit=src/rtl/dirscan.prg

  hb prepare
  hb index "$unit" -I include
  hb at "$unit" 90 30
  hb at "$unit" 76 11
  hb calls "$unit" --direction incoming --name HB_DOSCAN
  hb captures "$unit"
  hb verify "$unit"
)
```

A primeira posição retorna a LOCAL CPATH e sua inversa. A segunda
retorna a chamada de HB_DOSCAN, seu proprietário e o destino STATIC.
A lista de capturas inclui o bloco do AEVAL que usa ARESULT. Use
`--details` para obter dependências e os eventos por posição. O
relógio de emissão selecionado é parte do perfil.

## Atualização

```bash
(
  set -e
  lab=experiments/upstream-intelligence/18b-intramodule
  area=$(mktemp -d /tmp/hb-up18b.XXXXXXXX)
  trap 'rm -rf -- "$area"' EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  hb() { python3 -B "$lab/live.py" "$area" "$@"; }
  cp "$lab/fixtures/unit.prg" "$lab/fixtures/unit.ch" "$area/"
  unit="$area/unit.prg"

  hb prepare
  hb index "$unit"
  hb at "$unit" 9 13
  sed -i '1i// edição demonstrativa' "$unit"
  hb verify "$unit"
  hb update "$unit"
  hb at "$unit" 10 13
  hb at "$unit" 9 13 --history 1
)
```

A consulta histórica usa o ticket 1 dessa área nova. Em uma área já
usada, o campo `generation` informa o valor correspondente. Com
mais de um perfil da unidade, passe `--profile` com o valor
retornado por `index` ou `verify`.

## Interface

| Operação | Argumentos após a área temporária |
| --- | --- |
| Preparar compiladores e banco | `prepare` |
| Coletar e promover | `index PRG [-I DIR]... [-D NOME=VALOR]... [--mode 0\|3]` |
| Coleta separada | `collect PRG`, com a mesma receita de indexação |
| Importar ou reimportar | `import TICKET` |
| Verificar a geração corrente | `verify PRG [--profile PERFIL]` |
| Recompilar com a receita ativa | `update PRG [--profile PERFIL]` |
| Ir ao alvo e ver a inversa | `at PRG LINHA COLUNA [--file CH]` |
| Reabrir uma declaração já retornada | `refs PRG GERAÇÃO:ID` |
| Listar variáveis e escopos | `symbols PRG`, `scopes PRG` |
| Listar funções e procedimentos | `functions PRG` |
| Chamadas e referências de funções | `calls PRG [--name NOME \| --at LINHA COLUNA] [--direction incoming\|outgoing] [--kind call\|function_ref\|all]` |
| Descritores destacados e suas declarações | `captures PRG [--at LINHA COLUNA]`, com a posição de um bloco |
| Proveniência, inclusive histórico | Consultas aceitam `--details` e `--history GERAÇÃO` |

`--at` filtra pelo proprietário imediato para chamadas originadas.
Para chamadas recebidas, a posição deve identificar a declaração da
rotina. O nome é um seletor de consulta sobre o catálogo compilado.
Vínculos publicados dependem da seleção nativa. Para expandir a
navegação a blocos internos, consulte `scopes` ou siga
`lexical_owner` e seu campo `parent`. Um seletor ambíguo devolve
diagnóstico.

Uma lista vazia conta apenas os usos observados. A área do índice
armazena a receita da invocação direta e os documentos coletados.
Trate o diretório como dados locais de desenvolvimento. Veja os
limites de origem e as condições de atualidade no contrato.

## Regressão

```bash
experiments/upstream-intelligence/18b-intramodule/reproduce.sh
```

Executa duas rodadas independentes e limpa automaticamente as áreas
de teste. `--projection` emite a projeção comparada e `--evidence`
emite as medições, resultados e hashes das duas rodadas.
