# Upstream 14

Execute na raiz do checkout com o build oficial disponível.

```bash
lab=experiments/upstream-intelligence/14-class-messages
"$lab/reproduce.sh"
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg original at 206
python3 -B "$lab/hbmsg.py" src/rtl/dbedit.prg original at 97
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg original method HBGetList Settle
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg original function 2
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg original refs 11
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg sem-c53 at 184
python3 -B "$lab/hbmsg.py" kinds.prg original at 2 39
```

`at` aceita coluna opcional, em bytes, a partir de 1. Use
`--path` depois da posição para consultar um CH. A saída distingue
a grafia física, o seletor normalizado, o símbolo nativo e a operação.
Identidades numéricas são locais ao par unidade/perfil. Use
`--revision HASH` antes dos argumentos posicionais para exigir
a revisão de entrada indicada no JSON. A revisão identifica os
arquivos lidos. O perfil identifica as opções de compilação.
`function` lista os envios do proprietário lexical. `refs`
usa o ID da declaração aceita. `method` filtra por classe e
seletor, com a cadeia da construção, da instalação compilada e
da referência nativa. `dynamic_target` permanece nulo.

`--data` permite consultar uma projeção alternativa. A consulta
exige integridade dos dados e paridade do perfil. A ausência de
um resultado indica evidência insuficiente no recorte publicado.

[Relatório](REPORT.md) · [Gabarito](EXPERIMENTS.md) · [Base e ambiente](BASE.md)
