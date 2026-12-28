# Consulta em PRG inédito

Na raiz do checkout, instale a ABI 11 em um prefixo privado. Informe
o diretório do projeto e o caminho relativo do PRG. As posições são
linha e coluna em bytes, ambas começando em 1. Acrescente `-I` ao
`init` quando a receita direta exigir um diretório de includes.

```bash
area=$(mktemp -d /tmp/hbci-prg.XXXXXXXX)
tool=experiments/upstream-intelligence/hbci
python3 -B "$tool/install.py" install --prefix "$area/prefix" --compiler-source "$PWD"
projeto=/caminho/do/projeto
prg=arquivo.prg
linha=3
coluna=10
hbci=("$area/prefix/bin/hbci" --project "$projeto" --state-dir "$area/state" --profile direto)
"${hbci[@]}" init --file "$prg" --warnings 3
"${hbci[@]}" index --details
"${hbci[@]}" declared-type --at "$prg" "$linha" "$coluna"
"${hbci[@]}" references --at "$prg" "$linha" "$coluna"
"${hbci[@]}" rename --at "$prg" "$linha" "$coluna" --to NovoNome
```

Para uma declaração com `AS NUMERIC`, uma consulta sustentada de tipo
retorna `explicit`. Uma produção vazia observada retorna `absent`.
O comando legado de renomeação devolve `decision: refused` e
`rule: authority.rebinding` em um perfil corrente. Nesta entrega
experimental não há ação instalada capaz de liberar um diff de
renomeação. O cliente Harbour da primeira entrega continua disponível
em [native-declarations/client.prg](../native-declarations/client.prg).

```bash
lab=experiments/upstream-intelligence/native-rename
"$lab/reproduce.sh" 894703
"$lab/reproduce-enumerator.sh"
```
