# Efeitos no Linux x86-64

Na raiz do checkout com as ferramentas GCC de Harbour já construídas, use uma área privada. A instalação é temporária. O projeto contém controles estáticos sem provedor. Não execute esse conjunto como aplicação.

```bash
area=$(mktemp -d /tmp/hbci-guide.XXXXXXXX)
base="$PWD/experiments/upstream-intelligence"
project="$area/project"
state="$area/state"
cli="$area/install/bin/hbci"
cp -R "$base/61-65-effects/fixtures" "$project"
cp "$base/60a-60e-architecture/fixtures/graph.prg" "$project/"
python3 -B "$base/hbci/install.py" install --prefix "$area/install" --compiler-source "$PWD"
bin/linux/gcc/hbmk2 "$base/51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -w3 -es2
hbci_fx() { "$cli" --project "$project" --state-dir "$state" --profile fx "$@"; }
hbci_fx init --mode 0 -I "$PWD/include" --file blocks.prg --file graph.prg --file leaf.prg \
  --file main.prg --file middle.prg --file scopes.prg --file shared.prg
hbci_fx index --details
hbci_fx status
```

## Codex

> Use o HBCI instalado no perfil fx. Quais rotinas podem escrever em X a partir de Main? Quais argumentos de Change podem ser alterados? Quais valores de Shared podem compartilhar conteúdo? Que estado escapa de Counter? Que estado externo Scopes pode alterar? O que falta resolver em FlowUnknown? Separe evidência, hipótese e limite de cobertura e cite o snapshot.

## CLI e cliente Harbour

O [fonte completo](../51-55-calls/client.prg) compila no comando acima. O script repete as perguntas com duas linhas por página no cliente. A CLI imprime uma página de até 100 linhas por pergunta.

```bash
for pair in "Main write" "Change argument" "Shared alias" "Counter escape" "Scopes external" "FlowUnknown unknown"; do
  read -r name effect <<< "$pair"
  hbci_fx effects --name "$name" --effect "$effect" --limit 100
  "$area/client" "$cli" "$project" "$state" fx effects "$name" 4 "$effect" "" 2
done
hbci_fx effects --name Main --effect write --variable X
hbci_fx effects --name UnknownAlias --effect write
hbci_fx effects --name Again --call-depth 2 --effect unknown
```

| Entrada | Resultado que pode ser conferido |
|---|---|
| Main | Sete escritas. Cinco têm destino X contando a inicialização e os dois pares encaminhados. As outras duas atingem os formais locais de Relay. A seleção entre unidades fica condicional |
| Change | A é atualizado no prefixo e B num ramo. A visibilidade das atribuições depende da forma de passagem |
| Shared | A e ALIASA compartilham uma origem, B tem outro contexto. H e OTHER, O e ALIASO compartilham origens possíveis. AClone e envio ao objeto têm fronteiras |
| Counter | O bloco retornado escapa. Consulte também capture para N |
| Scopes | Examine binding.access, scope_label, alias e as operações de STATIC. Uma declaração por si só não comprova escrita. A restauração da área foi observada na fixture isolada |
| FlowUnknown | Falta o provedor externo. Nenhuma conclusão de pureza |

Use `--offset` com o `next_offset` da resposta e `--expect-snapshot` com o número recebido. Para histórico use `--snapshot` ou preencha o argumento vazio do cliente. O argumento 4 é reservado para profundidade do cliente cumulativo. Em effects a CLI usa quatro chamadas por padrão. `stale` exige nova coleta por `hbci_fx update` ou consulta histórica explícita. O cliente recusa o estado obsoleto com código 4. Após a sessão remova somente a área privada criada aqui.

Amostras, tamanhos e tempos em [results/effects.json](results/effects.json). O custo do cliente inclui um processo da CLI por página. Para a prova ELF da outra fixture Main, use `reproduce.sh project`. Não transfira o recibo entre as duas fixtures.
