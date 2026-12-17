# Prova de TROCAR e dos limites de substituição

Use a pasta que contém prova.prg, switch.ch e use.ch. O exemplo começa
com as quatro regras publicadas e imprime também o valor inicial.
O primeiro include de use.ch ocorre dentro de switch.ch e o segundo no
programa principal, após TROCAR Um. Cada inclusão executa MOSTRAR uma vez.

Com harbour e hbmk2 no PATH, execute em uma cópia dessa pasta em Linux.

```sh
harbour prova.prg -n -q0 -w3 -gh -p -p+
cat prova.ppt prova.ppo
hbmk2 prova.prg -gtstd -q0 -quiet && ./prova
harbour prova.prg -n -q0 -w3 -gh -p -p+ -dOUTRO
cat prova.ppt prova.ppo
hbmk2 prova.prg -gtstd -q0 -quiet -dOUTRO && ./prova
```

Cada compilação substitui os arquivos da anterior. Para guardar as provas
separadamente, inclusive as variantes, use um diretório de saída novo.

```sh
python3 provar.py "$(dirname "$(command -v harbour)")" resultados
```

| Diretório | Variação | Resultado |
|---|---|---|
| normal | Sem -dOUTRO | 1 2 1 |
| outro | Com -dOUTRO | 1 3 1 |
| comando | TROCAR Dois ; MOSTRAR | 2 2 |
| expressao | TROCAR Dois ; OutStd( LER(), hb_eol() ) | 1 2 |
| direto | TROCAR Dois ; OutStd( DESTINO(), hb_eol() ) | 1 2 |
| separado | TROCAR Dois e MOSTRAR em linhas diferentes | 2 |
| sem_undef | Retira #undef e seu separador | W0002 e 2 |
| continuacao | Um ponto e vírgula ao fim da linha antes de #define | E0016 |
| duplo | Dois pontos e vírgulas ao fim da linha antes de #define | 2 |

Nos casos comando, expressao e direto, o segundo número vem de MOSTRAR
na linha seguinte. Confira a ordem de LER() e TROCAR Dois em prova.ppt.
O .ppt registra substituições. O .ppo mostra o texto resultante e stdout.txt
registra a execução. compiler.txt guarda os diagnósticos. O caso que falha
na compilação não possui stdout.txt.

A referência usada foi a master c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64,
Harbour 3.2.1dev r2612110204, Linux GCC, sem HB_CLP_STRICT.
