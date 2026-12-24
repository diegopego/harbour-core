
## API opcional

No Bash, execute a partir da raiz do pacote. Mantenha a mesma invocação
do shell para os comandos que compartilham uma sessão.

```bash
coproc HB { python3 -B tools/consult.py; }
send() {
  printf '%s\n' "$1" >&"${HB[1]}"
  IFS= read -r response <&"${HB[0]}"
  printf '%s\n' "$response"
}
snapshot() {
  python3 -c 'import json,sys; print(json.loads(sys.argv[1])["snapshot"])' "$response"
}
# Troque ID pelo diretório da tarefa.
send '{"id":1,"op":"open","root":"tasks/ID","project":"projeto.hbp"}'
s=$(snapshot)
```

Use perfil `default` ou `own-worker` (`-dOWN_WORKER`) em `open`.
Os campos adicionais de cada pedido são:

| Operação | Campos junto de `id`, `op` e `snapshot` |
| --- | --- |
| resolve | `file`, `line`, `byteColumn` (linha e coluna UTF-8 a partir de 1) |
| references | `file` e `name` da declaração, ou sua posição; `limit`, `cursor`, `detail` opcionais |
| diagnostics | nenhum |
| detail | `handle` com o valor de `details` |
| update | `changes`: lista de objetos com `file`, `start`, `end`, `expected`, `text`. Offsets em bytes a partir de 0, fim exclusivo. |
| release | nenhum |

A simulação retorna um snapshot novo. Confira `valid` e os diagnósticos.
`candidate` indica hipótese e `bound` indica vínculo no perfil observado.
`native-use` indica emissão observada. Alcance em execução e despacho dinâmico
exigem investigação complementar. `totalKnown` conta observações e
`physicalIntervals` conta intervalos físicos distintos nas referências.
Os detalhes expiram quando o snapshot é liberado, a sessão acaba ou o limite
de 64 respostas recuperáveis é atingido. Em outra execução do shell, repita
a abertura e as simulações necessárias, use os IDs novos e contabilize os
pedidos e o tempo da reconstrução. Use `--format full` para JSONL integral.
