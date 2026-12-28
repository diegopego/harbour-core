# Consulta de impacto em Linux x86-64

Na raiz do checkout com GCC, bin/linux/gcc e archives do Core construídos, use Bash. A consulta lê o snapshot. Apenas o preparador executa a fixture revisada, numa VM ST temporária com unshare e bwrap. Exige namespaces de usuário e rede disponíveis. Nunca substitua a fixture por um aplicativo.

```bash
area=$(mktemp -d /tmp/hbci-guide.XXXXXXXX)
base="$PWD/experiments/upstream-intelligence"
lab="$base/66-70-dispatch"
cli="$area/install/bin/hbci"
python3 -B "$base/hbci/install.py" install --prefix "$area/install" --compiler-source "$PWD"
bin/linux/gcc/hbmk2 "$base/51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2
pin=$(python3 -B "$lab/demo.py" "$area" "$cli" "$area/client")
hbci_demo() { "$cli" --project "$area/source" --state-dir "$area/state" --profile dispatch "$@"; }
hbci_demo status
```

## Codex

> Use HBCI no projeto source do exemplo, perfil dispatch. Quais corpos podem receber Result? Que chamadas merecem revisão se Parent mudar? Qual classe forneceu o método na sessão indicada pelo recibo pin, qual corpo executou e que mudança chegou a N? Separe o que está comprovado do primeiro elo ausente. Explique também de quais declarações veio o nome compilado do método de Child. Cite snapshot, sessão e IDs sem executar o projeto.

## CLI

```bash
hbci_demo dispatch --name Result --limit 100
hbci_demo dispatch --name Result --evidence "$pin" --limit 100
hbci_demo dispatch --name Result --details --limit 100
hbci_demo classes --name Result --details
hbci_demo uses --name ExternalResult
hbci_demo effects --name Factory --effect escape
```

## Harbour

O [cliente de processo compilável](../51-55-calls/client.prg) valida schema e versão, fixa o snapshot nas páginas seguintes, acumula rows e devolve entry e gaps. O argumento 1 ocupa o campo de profundidade dos comandos anteriores. Cada página inicia um processo.

```bash
"$area/client" "$cli" "$area/source" "$area/state" dispatch dispatch Result 1 "" "" 5
"$area/client" "$cli" "$area/source" "$area/state" dispatch dispatch Result 1 "$pin" "" 5
```

A primeira pergunta dá quatro candidatos, sete ocorrências e três chamadas dinâmicas de relevância incerta. A segunda acrescenta 14 seleções observadas. Examine evidence.provider, frame, body, receiver, capture e caller_write nas linhas observed. Side permanece candidata. Parent executa no frame MIDDLE:RESULT. O contador chega ao chamador como 11, 12 e 31. Em SplitClass, build_selection contém o símbolo final de provider.o. Sem recibo, ExternalResult é candidato externo. A chamada do bloco e a passagem pelo formal são eventos diferentes. Os IDs de dois envios da mesma linha continuam alternativas para os dois offsets. Não altere ambos por dedução.

Para o nome CHILD_RESULT consulte spelling_fragments e implementation_steps em candidate com --details. O cliente comum solicita a forma compacta. Para obter a mesma evidência detalhada pelo cliente use o modo dispatch-details abaixo.

```bash
"$area/client" "$cli" "$area/source" "$area/state" dispatch dispatch-details Result 1 "" "" 5
```

O recibo SHA256@arquivo deve vir do coordenador confiado da fixture. O hash fixa bytes e não autentica autores. Para paginação manual passe --offset com next_offset e --expect-snapshot com snapshot. Para rever o estado anterior use --snapshot e o recibo daquela geração, ou preencha o argumento vazio após pin no cliente. Atualize com hbci_demo update após mudanças. Obsolescência, versão ou perfil divergente impedem o uso corrente da prova. Para C53 execute reproduce.sh identity. Para o controle ELF execute reproduce.sh product. Amostras de tempos e tamanhos em [results/impact.json](results/impact.json). Ao terminar descarte apenas a área privada criada acima.
