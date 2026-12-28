# Harbour · autorização de fronteira

O [cliente anterior da ABI 10](../51-55-calls/HARBOUR.md) continua aplicável.
Este exemplo Linux usa o mesmo protocolo CLI e os mesmos arquivos do
[guia de consulta](USAGE.md). Após a preparação de `lab` e `area`:

```bash
bin/linux/gcc/hbmk2 "$lab/client.prg" "-o$area/client" -gtcgi -quiet
"$area/client" "$area/bin/hbci-trust" "$area" "$area/bound.json" "$area/direct.json"
"$area/client" "$area/bin/hbci-trust" "$area" "$area/bound.json" "$area/macro.json"
```

O teste compara os bytes emitidos nos dois casos com a CLI. O filho
é iniciado por hb_processRun e o cliente transporta seu JSON. A decisão
`granted: false` ainda é uma resposta válida do processo. Em caso de
falha no transporte, o cliente devolve erro de processo.
