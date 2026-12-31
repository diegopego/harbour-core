# registration · ABI 16 · hbci.registration 1

Na raiz limpa, Linux x86-64 com as ferramentas de INSTALL.md e Core construído,
em namespace privado sem rede, use um estado novo por perfil.

```bash
E=experiments/upstream-intelligence
D=$(mktemp -d /tmp/registration.XXXXXXXX)
export TMPDIR=$D HOME=$D
python3 -B "$E/hbci/install.py" install --compiler-source . --prefix "$D/p" --reference "$D/ref"
python3 -B "$E/hbci/install.py" verify --prefix "$D/p" --reference "$D/ref"
h=$D/p/bin/hbci
u=src/rtl/tgetlist.prg
q=("$h" --project "$PWD" --state-dir "$D/state" --profile w3)
"${q[@]}" init --file "$u" -I "$PWD/include" --warnings 3
"${q[@]}" index
"${q[@]}" registration --at "$u" 89 11 --details >"$D/page"
id=$(python3 - "$D/page" <<'PY'
import json,sys
page=json.load(open(sys.argv[1]))
assert (page['schema'],page['version'],page['state'],page['resolution']) == ('hbci.registration',1,'current','observed')
row, = [x for x in page['rows'] if x['kind']=='send']
print(row['id'])
PY
)
"${q[@]}" registration --id "$id"
bin/linux/gcc/hbmk2 "$D/p/lib/hbci/current/registration-client.prg" -gtstd -o"$D/client"
"$D/client" "$h" "$PWD" "$D/state" w3 "$u" 89 11
"$D/client" "$h" "$PWD" "$D/state" w3 "$id"
```

O cliente Harbour transporta JSON e status da CLI. Conferir ambos.
Em estado stale atualizar e recolher IDs. Um ID e identifica o envio
e a expressão, m identifica o token da declaração. IDs numéricos internos
valem somente na coleta. Refazer índice ao mudar de instalação. Guardas
antigas de call-relations/2 podem recusar o transporte 16. Distribuir a
guarda atual com o produtor, preservado o consumo de respostas 15.

A posição em bytes procura nas origens físicas, inclusive entradas do
mesmo padrão substituído pelo PP. sources inclui contexto compartilhado,
inclusive CH, e pode selecionar múltiplos envios. direct_sources no
escopo segue somente a cadeia de origem do token da rotina. --details
mostra a receita e o grafo do envio. A declaração é linha independente,
sem chave de vínculo com o envio. Conferir counts por categoria. Sem
paginação nesta consulta. Ausência de linhas indica falta de testemunho.

No exemplo, selector é ADDMETHOD. A intenção de registrar GetReadVar
é interpretação da construção à luz de hbclass.ch e tclass.prg.
arguments expõe posição estrutural, string direta de até 256 bytes
(literal_hex preserva bytes) e referência com selection F e provider
local quando comprovados. As posições não definem papéis de método.
Uma lista pode conter várias referências ou nenhuma. A expressão do
receptor não certifica sua classe. first_missing localiza lacunas por
linha e referência. products identifica C, PPO e PPT da compilação.
Nenhum executável selecionado, instalação na VM ou despacho certificado.
Não usar como autorização de edição ou de execução.
