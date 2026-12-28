# Mesma consulta pelo cliente Harbour

Após a instalação temporária da [CLI](USAGE.md), compile o cliente
de processo usado no ciclo 13:

```bash
bin/linux/gcc/hbmk2 "$lab/../81-85-trust/client.prg" -w3 -gtcgi -o"$bin/client"
"$bin/client" "$bin/hbci-types-evidence" "$lab" results/matrix.json split-declared-w3-mutant
```

O laboratório conferiu equivalência byte a byte com a CLI em processo
novo. A consulta usa a matriz histórica. O significado da resposta
continua vinculado ao perfil e produto registrados.
