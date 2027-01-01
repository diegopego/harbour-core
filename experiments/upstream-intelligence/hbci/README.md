# hbci · Harbour Code Intelligence

## N8 · HBCI 0.19.0, ABI 16

[Instalação, CLI, cliente Harbour e transporte decimal](FLOW.md) ·
[relatório](../native-control-flow/REPORT.md) ·
[consulta independente](../native-control-flow/PROMPT.md).
O comando flow recompila uma unidade confiável. Use somente para
fluxo normal estrutural na geração consultada. As versões e SHAs
das entregas anteriores abaixo identificam seus pacotes históricos.

## S4 · HBCI 0.18.0, ABI 16

[Instalação, CLI, cliente Harbour e guarda](ARCHIVE-EVIDENCE.md) e
[pergunta independente](../s4-archive-evidence/PROMPT.md). Use o
perfil de eventos e um build explícito. A opção --archive acrescenta
evidência de membro no produto instrumentado v4. Sem ela permanece a
consulta direta v3. Verifique a referência externa. Os limites e
comandos abaixo são de versões anteriores.

## S3 · HBCI 0.17.0, ABI 16

[Consulta instalada e migração](NATIVE-EVIDENCE.md) e [pergunta de uso](../s3-native-evidence/PROMPT.md). Para seleção estática use somente o perfil de eventos, resposta 3 e guarda própria. As instruções anteriores de observe-link, contexto --build de usos e produto 1 ou 2 são históricas. Os planos HBP sem --native-evidence continuam exploratórios.

## N7 · HBCI 0.16.2, ABI 16

[Navegação entre PRGs](SINGLE-BUILD.md) e [pergunta neutra](../native-single-build/PROMPT.md). Construção explícita com --all-units, seleção estática e escopo de emissão.

## N6 · HBCI 0.16.1, ABI 16

[Construção, CLI e cliente Harbour](PRODUCT-PROVIDER.md) e [pergunta neutra](../native-product-provider/PROMPT.md). Seleção estática no produto indicado. Usar somente com HBP confiável e revisado.

## S2 · HBCI 0.15.0, ABI 15

Use o [contrato de consulta 2](CALL-RELATIONS.md) e a [guarda da árvore](AUTHORITY.md).
Consulte as [falhas estritas e limites](../s2-integrity/REPORT.md) antes de automatizar.

## N4 · ABI 15

[Instalação, consulta de chamadas e cliente Harbour](CALL-RELATIONS.md) ·
[Pergunta neutra](../native-call-relations/DISCOVERY.md). Reindexe em
novo estado. As projeções anteriores mantêm seus limites.

## N3 · ABI 14

Use a [consulta instalada e o cliente Harbour](EXPRESSION-ORIGIN.md) para
seguir um identificador na posição física e a [prévia](RENAME-PREVIEW.md)
para revisar um novo nome de parâmetro ou LOCAL. [Pergunta de descoberta](../native-expressions/DISCOVERY.md).
As seções anteriores à ABI 14 são históricas.

## Vigente após 80E

Com o [cliente Harbour](../51-55-calls/client.prg) compilado, use `"$area/client" "$cli" "$PWD" "$area/state" intl audit utils/hbi18n/hbi18n.prg Len`.

[Preparação, três interfaces e limites](../80a-80e-authority/USAGE.md). A auditoria de Len mantém cinco sítios e cobertura parcial. Exemplos anteriores de rename, classes, fields, efeitos, fluxo e candidatos de despacho são históricos. Essas capacidades dependentes foram retiradas ou retornam lacunas. Permanecem mensagens observadas, sessões explícitas, vínculos e grafo de chamadas. Esta ressalva prevalece sobre o texto anterior abaixo.

Ferramenta experimental para indexar, atualizar e consultar fontes Harbour
com o compilador oficial instrumentado. A interface principal devolve JSON.
O [guia de instalação](INSTALL.md) cobre versões, prefixo, dados e manutenção.
O [contrato](CONTRACT.md) explica alcance e interpretação de resultados.
O [guia para Codex](AGENTS-HBCI.md) pode ser incorporado ao AGENTS.md do operador.

```bash
HBCI="$HOME/.local/bin/hbci"
CORE=/caminho/para/harbour-core
"$HBCI" doctor
"$HBCI" --project "$CORE" --profile core init --make core
"$HBCI" --project "$CORE" --profile core index
"$HBCI" --project "$CORE" --profile core status
"$HBCI" --project "$CORE" --profile core functions --name Alert
"$HBCI" --project "$CORE" --profile core callers --name Alert --kind call
"$HBCI" --project "$CORE" --profile core dependencies --unit src/rtl/tgetlist.prg
"$HBCI" --project "$CORE" --profile core impact --unit include/hbclass.ch
```

Use `--project`, `--state-dir` e `--profile` antes do subcomando. Para um
projeto externo, selecione `init --dir src -I include` e acrescente apenas
defines que pertençam à receita. Use perfis separados para receitas diferentes.
A presença de um PRG em um diretório selecionado autoriza a tentativa na
receita direta daquele perfil. Cada recusa aparece no relatório do índice.

```bash
"$HBCI" --project "$CORE" --profile core definition --at src/rtl/alert.prg 51 13
"$HBCI" --project "$CORE" --profile core messages --name Settle --unit src/rtl/tgetlist.prg
"$HBCI" --project "$CORE" --profile core classes --unit src/rtl/tgetlist.prg
"$HBCI" explain --state external_ambiguous
```

Para um contexto C experimental, aponte a ferramenta para bibliotecas
Core existentes em Linux/GCC. A tabela de símbolos dos archives da receita
oferece candidatos sem indicar os arquivos C. Use `--archive` para acrescentar
fontes explícitas e `-I` para configurar os headers C. A descoberta por
archive identifica membros e símbolos. Para navegar até o corpo C físico,
o adaptador tenta DWARF no membro selecionado. `--prove-source`
também permite conferir membros sem DWARF contra uma reconstrução pelo Make
oficial do RTL. O vínculo físico exige identidade byte a byte com o membro
selecionado. A coordenada usa uma compilação de diagnóstico, com verificação
da seção e do símbolo.

```bash
"$HBCI" --project "$CORE" --profile core observe-link --unit src/rtl/alert.prg
"$HBCI" --project "$CORE" --profile core builds
# Substitua BUILD pelo ID devolvido por observe-link.
"$HBCI" --project "$CORE" --profile core uses --unit src/rtl/alert.prg \
  --name hb_ColorIndex --build BUILD
"$HBCI" --project "$CORE" --profile core uses --unit src/rtl/alert.prg \
  --name hb_gtAlert --build BUILD --details
```

`--snapshot N` abre a história explicitamente. Para paginar uma visão
corrente, envie `--expect-snapshot N --offset OFFSET` com o valor devolvido
em `next_offset`. `--details` pode incluir metadados extensos. Comece
pelo resultado padrão e abra o detalhe sobre uma unidade ou relação.

Para um perfil executável HBP Linux/GCC já indexado, `builds --details`
lista os comandos C, archive e link apresentados por hbmk2 em `-traceonly`.
Use `observe-link --from-hbmk-plan --unit ARQUIVO --lib-dir BIBLIOTECAS`
para aproveitar as unidades, opções C e sequência de bibliotecas da receita
compatível. O link de prova tem comandos e identidade próprios. O adaptador
recusa flags e bibliotecas fora do subconjunto revisado.

## Percursos e controles de execução

```bash
"$HBCI" --project "$CORE" --profile core path --at src/rtl/alert.prg 57 21 --build BUILD
"$HBCI" --project "$CORE" --profile core messages --unit src/rtl/tgetlist.prg \
  --name Settle --project-candidates --candidate-limit 10 --candidate-offset 0
"$HBCI" --project "$CORE" observe-runtime --allow-fixtures
"$HBCI" --project "$CORE" observe-runtime --allow-fixtures --trace-vm
```

`path` aceita `--at` ou o `--id` de uma ocorrência devolvida por
`uses` ou `messages`. Cada fase expõe sua própria evidência. A chave
`first_missing` aponta a primeira fase com evidência ausente. Um build
posterior pode comprovar seleção mesmo quando falta uma origem PP ou
um endereço P-code. A posição inicial e a posição após otimização aparecem
separadas quando confirmadas pelo observador. A execução mantém identidade
e resultados próprios.

`messages` informa a contagem de candidatos, a paginação interna e se a
travessia de caminhos atingiu o limite. `--project-candidates` inclui
as gerações aceitas do snapshot, com custo adicional de leitura dos fatos de
classes. Use `--expect-snapshot` junto à continuação. Candidatura por seletor
continua condicionada ao despacho da VM.

`observe-runtime` executa as fixtures distribuídas com o HBCI. Use um checkout
confiável do Core com `harbour`, `hbmk2` e archives locais em Linux/GCC.
O ensaio usa diretório temporário, ambiente reduzido e limites de CPU,
memória, arquivo e tempo para a execução. A saída identifica receita,
produtos, sessão e as chamadas observadas na fixture, incluindo os HRBs.
`dispatch_paths` fornece a revisão, linha do envio, receptor, seletor,
entradas de corpos, frames e resultado de cada envio síncrono exercitado.
Com `--trace-vm`, o comando liga o C produzido pelo observador para a
fixture e cria uma VM privada que registra o opcode interpretado e a
seleção interna. O resultado confere slot e offset com o produto compilado.
A indexação estática continua pelo fluxo `init` e `index`.

## Diagnóstico e descoberta passiva

```bash
"$HBCI" --project "$CORE" doctor --inventory
"$HBCI" --project "$CORE" inventory --details
```

O inventário lista descritores sem abrir receitas ou executar ações.
A classificação é exclusiva por caminho, com extensões sem distinção
de caixa. A enumeração Git considera rastreados e novos não ignorados.
Fora de Git, percorre a árvore física sem seguir diretórios simbólicos.
O total inclui exclusões por motivo. Testes e exemplos aninhados recebem
famílias distintas. A presença de um CH físico não conta como inclusão em
uma unidade compilada.

## Projetos hbmk2

```bash
"$HBCI" --project "$CORE" --profile hbnf init --hbp contrib/hbnf/hbnf.hbp
"$HBCI" --project "$CORE" --profile hbnf index
"$HBCI" --project "$CORE" --profile hbnf builds --details
"$HBCI" --project "$CORE" --profile hbnf explain --unit contrib/hbnf/gcd.prg --details
```

`init --hbp` opta pela captura em `index` e `update`. Use um
executável hbmk2 de confiança por `--hbmk2` se ele estiver fora do
checkout e do PATH. Use `--harbour-include` para indicar os headers
quando o layout não for `bin/linux/gcc` no checkout. Repita
`--package /caminho/pacote.hbc` para oferecer dependências revisadas à
busca do hbmk2. Índices e produtos ficam no diretório de estado. Use uma
receita direta para casos fora do recorte suportado.

Para examinar uma família inteira e depois consultar um de seus perfis:

```bash
"$HBCI" --project "$CORE" index-projects --family contrib
"$HBCI" --project "$CORE" --profile hbp:contrib/hbnf/hbnf.hbp functions --name ft_GCD
"$HBCI" --project "$CORE" --profile hbhttpd init --hbp contrib/hbhttpd/hbhttpd.hbp \
  --package "$CORE/contrib/hbssl/hbssl.hbc"
"$HBCI" --project "$CORE" --profile hbhttpd index
"$HBCI" --project "$CORE" --profile hbhttpd packages --name hbssl
```

O lote abre um perfil por HBP e conserva diagnósticos individuais. Use
`--except HBP` para uma exclusão explícita. Ofereça pacotes adicionais com
`init --hbp ... --package ...` num perfil nomeado. `packages` mostra HBCs
que o hbmk2 informou processar. Consulte as funções no perfil da
biblioteca e as chamadas no perfil do consumidor.

O [roteiro de projeto externo](examples/PROJETO-EXTERNO.md) abre uma
aplicação em prefixo temporário, consulta dois perfis e atualiza o
índice após uma edição.

### Cadeias de inclusão

`hbci includes --unit caminho/main.prg` mostra a cadeia observada mais
curta de cada header. Use `--all` para percorrer as aberturas em ordem,
inclusive inclusões repetidas e buscas ausentes, e `--header caminho.ch`
para filtrar pelo caminho físico. Entradas pré-carregadas podem iniciar
cadeias próprias. Use `--limit` e `--expect-snapshot` na paginação.
Um resultado vazio cobre apenas as aberturas observadas naquele perfil.

`hbci rules --unit caminho/main.prg --name PICK` lista instalações,
seleções, substituições, remoções e descarte do contexto de PP. O campo
`rule` identifica a instância na geração `module`. Regras embutidas são
observadas quando usadas e podem aparecer sem posição da definição.

`hbci pp-calls --unit caminho/main.prg --name Funcao` lista decisões
de chamada cujo token passou pelo PP ou ficou sem posição no compilador.
`position=captured` indica uma origem física recuperada. `multiple`,
`composite` e `unavailable` mantêm a posição vazia. O alvo, quando
presente, é a rotina escolhida pelo compilador no módulo. As contagens
de `uses` continuam sendo de posições físicas. Uma chamada com
`position=captured` pode aparecer nas duas consultas.

`hbci pp-origin --unit caminho/main.prg --node 40 --expect-snapshot 1`
percorre os nós do resultado devolvido por `pp-calls`, incluindo
a definição da regra quando física. Use a unidade, nó e snapshot da
resposta anterior, ou `--snapshot` para consultar uma geração histórica.

`hbci pp-impact --header caminho/regra.ch --line 1` mostra aberturas
com impacto possível, expansões da regra nessa linha e decisões
de chamada com trilha até a expansão. `--column` limita à coluna
em bytes da definição. Compare dois perfis ou use `--snapshot` para
repetir a consulta antes de uma edição.

Use `--details` em `pp-origin` para ver o texto capturado e o
resultado renderizado pelo PP. As linhas de texto têm limites
explícitos. Para o lote HBP, use `index-projects --package caminho.hbc`
uma vez por pacote oferecido. O hbmk2 decide quais HBCs são usados.
Um perfil existente com outra lista de pacotes requer outra área de
estado para comparar os planos.

## Classes, escopos dinâmicos e campos

No perfil já indexado, o catálogo de classes mostra as construções e
instalações observadas com a trilha do PP. Use o ID `implementation`
em `functions --id` para recuperar a rotina e em `classes --id` para
voltar às instalações que a referenciam.

```bash
"$HBCI" --project "$CORE" --profile core classes --unit src/rtl/tgetlist.prg --name Settle --details
"$HBCI" --project "$CORE" --profile core messages --unit src/rtl/tgetlist.prg --name Settle
"$HBCI" --project "$CORE" --profile aliases init --file tests/aliasrt.prg -I include
"$HBCI" --project "$CORE" --profile aliases index
"$HBCI" --project "$CORE" --profile aliases fields --name Age --alias TEST
"$HBCI" --project "$CORE" --profile aliases variables --name Age
```

`messages` lista candidatos na unidade e pode devolver caminhos por
referências aos nomes dos construtores. A ausência de caminho indica que
a consulta não comprovou uma relação com aquele receptor. O destino em
execução permanece indeterminado.

`variables` mostra declarações e decisões de compilação fora da projeção
lexical. Use `definition`, `symbols`, `references` e `captures` para os
vínculos lexicais. `fields` inclui alias nomeado, área numérica, área
corrente e alias calculado. O campo `runtime_target` fica vazio. O filtro
`--alias` seleciona apenas o nome ou número observado. `events` conta
operações agrupadas na linha da consulta e `origins` preserva as trilhas
quando um mesmo trecho produziu mais de uma operação. A quantidade de
linhas mede os registros semânticos devolvidos. Para contagem física,
use os intervalos distintos de `site`.

Consulte [envios e referências de função](REGISTRATION.md) na ABI 16.
