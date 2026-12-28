# HBCI · Ciclo 14 · Tipos declarados e evidência oficial

Base `eae30392e3ea338762c4cc3db63134e01978ccf5`. Core
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. Diego declarou
GPT-6.2 Sol, Light, Standard e execução sem subagentes. O primeiro
commit, `1dcc153537`, arquivou a especificação de blob
`9822b52c5ff0168baa35ab12dcd636086944b868` nos dois caminhos.
A especificação do ciclo 13 está fixada em sua referência histórica.

| Etapa | Aceite | Resultado |
|---|---|---|
| 86 | Completo no recorte | Matriz `-w0/-w1/-w3`, `-es0/-es2`, identificadores legados, retorno inline inválido e projeto real hbtest via hbmk2. |
| 87 | Parcial | ABI 10 vincula três anotações a um parâmetro e dois locais homônimos. Assinaturas e membros seguem pendentes. Setter tipado verificado em execução. |
| 88 | Parcial | Atribuição, expressão, passagem por referência, excesso, argumento opcional, NIL, lacuna e ramos exercitados. Falta uma cadeia de verificação geral de valores e retornos. |
| 89 | Completo no recorte | Conversão explícita testada, premissa contraditada por valor e por origem, uso externo recusado, revogação e substituição do archive detectadas. |
| 90 | Parcial | Cadeia válida e mutante executadas em uma e três unidades, perfis legados, declarados e misto. Primeira falha observada em `Main`. Falta diagnóstico estático do retorno divergente. |

## Matriz por perfil e alcance

A [matriz JSON](results/matrix.json) registra 66 casos. Inclui
hashes dos binários usados, versão, receitas efetivas, entradas,
produtos, diagnósticos e observações. A referência a fonte vem do
checkout autorizado. A identidade dos binários locais também
fica registrada separadamente. Os testes executaram somente fixtures
em bwrap, com rede isolada, ambiente limpo e sem acesso ao checkout.

| Perfil | Fato demonstrado | Limite |
|---|---|---|
| PRG oficial `-w0/-w1` | Aceita `AS` em parâmetros e locais, `DECLARE` separado e membros. `Type`, `Cast`, `Assert`, `Numeric` e `Optional` continuam funcionando como locais no teste legado, com saída 15. | Classes e assinaturas de `DECLARE` não entram no catálogo nesses níveis. |
| PRG oficial `-w3 -es0` | Emite W0019 ao repetir a declaração de `Sample`. As duas ocorrências e os dois `Value` pertencem ao contexto sintático revisado de cada fixture. `-es2` promove o status e impede o produto. | Um aviso de duplicata não resolve a ligação entre declaração, símbolo, implementação e classe efetiva. Outros perfis não herdam esse fato. |
| PRG oficial em todos os níveis | O cabeçalho `FUNCTION Direct(...) AS NUMERIC` emite E0030 em AS. `Len()` emite E0021 pela aridade intrínseca. | Nenhum desses diagnósticos demonstra checagem de chamadas por assinatura do usuário. |
| hbmk2 real | `contrib/hbtest/hbtest.hbp` compila `core.prg` e o include oficial `error.ch`. A receita já traz `-w3 -es2`. O trace demonstra a precedência de `-w1` quando solicitado. Dois archives gerados. | Projeto compilado sem execução. O perfil do HBP não cobre outros HBCs, Make ou carregamento dinâmico. |
| Membro com `hbclass.ch`, `-w1/-w3` | Depois de atribuir 7, tentativa com texto emite erro de subcódigo 44 e conserva 7. | Execução do setter específico. A atribuição direta a local `AS NUMERIC` da outra fixture aceita texto. |
| Argumentos, `-w1/-w3` | Ausência completa dá PCount 0, NIL explícito 1, lacuna e NIL explícito com segundo argumento dão 2. Excesso é aceito. Referência altera o local de 5 para 6, a expressão produz 6 e o ramo alternativo devolve NIL. | A origem sintática da lacuna termina na emissão comum de NIL. Um `PUSHNIL` isolado não identifica a origem. |
| Cadeia simples e separada, legado, `-w1` e `-w3` declarados | A versão válida imprime 1, 2 e 22. A mutante compila e imprime 1 e `bad`, seguida de BASE/1081. Os produtos declarados de -w1 e -w3 coincidem por layout e variante. Reconstruções legadas repetidas com o mesmo caminho produzem binários e stdout idênticos dentro de cada layout. | Paridade repetida dentro das receitas testadas. Valores observados não provam os retornos de outros caminhos. |
| Misto, Main declarado `-w3`, archive legado `-w1` | Mapa GNU ld confirma a seleção dos dois provedores no produto. Válido e mutante mantêm a mesma sequência observada dos outros perfis. | A seleção do archive vale para aquela linkedição. O catálogo do consumidor não certifica sua implementação. |

## Onde a evidência acaba

As declarações dos parâmetros, locais e membros estão nas fontes
revisadas. A revisão das produções e estruturas comprova onde o
compilador registra os dados. No perfil direto da ABI 10, a CLI
exporta o ID de destino, o dono, o intervalo em bytes e a geração
para o parâmetro e os dois locais homônimos. Posições revisadas pelo
operador associam as três anotações a esses IDs no mesmo snapshot.
O campo de tipo segue como declaração do operador. A ABI 10 não
exporta o tipo interno nesse evento. Os perfis do compilador
sem observação continuam com anotações pendentes, assim como
retornos e membros no perfil ABI 10. O primeiro elo desses últimos
é o ID do catálogo ligado ao corpo ou registro efetivo.
[Identidades da ABI 10](results/bindings.json)

Ausência de DECLARE para
`Other`, catálogo não criado em `-w1` e duplicata de `Sample`
são estados distintos. A edição na mesma unidade troca o tipo de retorno da segunda
declaração de Sample para ARRAY e exige revalidação. Controles
independentes comparam CH transitivo, produto e provedor.
Uma mudança efetiva do CH transitivo também produz diagnóstico de
compilação, marca a visão válida como histórica e permite nova
compilação depois de restaurar os bytes.

No mutante com interface preservada, o retorno fisicamente está em
`fixtures/leaf.prg:12`, onde o PPT registra `BAD_RESULT` expandido
para `"bad"`. A definição revisada está em `fixtures/chain.ch:5`.
A primeira falha relatada pela VM está em `fixtures/main.prg:12`
ou `fixtures/single.prg:12`, conforme layout. O trace registra
`ADD_TWENTY(a)` expandida para `(a + 20)`, cuja definição revisada
está em `fixtures/chain.ch:4`. O primeiro elo anterior ao erro
é a verificação oficial da expressão de retorno da folha contra
a interface declarada. Os casos diretos de PP têm receita própria
registrada, com os mesmos defines do perfil declarativo examinado.
O trace não resolve o lineage de todos os tokens.

## Conversão, confiança e origem

O provedor 1 produz texto `"41"`, confirmado por `ValType`. A
conversão explícita com verificação de ida e volta da fixture retorna
41 numérico. A entrada `"abc"` e o provedor 2, que entrega
`"bad"`, são recusados. A premissa declarada de retorno numérico
continua falsa mesmo quando a conversão do provedor 1 funciona.
O método de conversão tem alcance restrito ao formato escolhido
pela fixture.

O manifesto do 13 responde `granted=true` para a origem
`physical-unit` alegada pelo chamador no teste do header.
O PPT de `fixtures/boundary.prg:10` registra a expansão de
`BOUNDARY_CALL()`. A regra revisada vem de `fixtures/boundary.ch:1`.
Com esse controle independente, o caso contraditório conserva
`certified=false` e promoção recusada. Quando a origem informada
é header, o manifesto recusa a concessão. O exercício de revogação
desabilita a concessão e o sítio fora da fronteira recebe `no-grant`.
A revisão do arquivo do primeiro archive passa, o segundo exige
revalidação. Separadamente, cada mapa de link aponta para o objeto
realmente selecionado naquele executável.

## Interfaces, custo e recuperação

[CLI](USAGE.md) e [cliente Harbour](HARBOUR.md) responderam à mesma
consulta com igualdade de bytes. O [prompt](CODEX.md) pede a
mesma evidência. A descoberta Codex independente ficou pendente,
com [desafio](DISCOVERY.md) e [gabarito](DISCOVERY-EXPECTED.md)
separados. A ABI 10 e o protocolo instalado preservam as versões do ciclo anterior.
A CLI nova é um leitor independente de matriz arquivada.

No ensaio preservado, quatro respostas da CLI em processo novo
levaram 29,553, 28,296, 33,243 e 40,941 ms. Cliente Harbour
isolado em 138,205 ms, com 6.660 bytes de saída. A edição de CH
até o primeiro diagnóstico levou 2,155 ms, incluindo processo,
compilação e coleta da saída. A matriz guarda os tempos de build
e execução por caso. O leitor não mantém estado persistente.
Inicialização, leitura, composição e transporte da resposta
são medidos em conjunto. Pico RSS dos filhos 56.060 KiB,
estado temporário de 5.061.708 bytes. Uma execução serial do
coletor com concorrência do replay histórico no ambiente.
Amostras publicadas sem extrapolar percentis ou custo do modelo.
No perfil separado da ABI 10, este PRG coletou 250.255 bytes em
4,135 ms e registrou 24,799 ms de decode e 8,631 ms de persistência.
Essas parcelas pertencem ao índice direto da ABI 10.
A matriz 8B não foi repetida, pois a arquitetura instalada permaneceu
na ABI 10.

## Regressão cumulativa

O caminho instalado da ABI 10 conservou as 18 receitas com perfis,
status e projeções lexicais de 80E, inclusive as duas recusas previstas.
Core Make aceitou 112 de 112 a frio e reaproveitou 112. RTL aceitou 74
e excluiu 38 de 112 conforme o perfil, com 74 reaproveitadas.
Adoção permaneceu em 11/12. A consulta de GetReadVar retornou zero
linhas e `authority.class_registration`. A troca de CH e a falha
E0020 continuaram exercitadas com histórico separado. A distribuição
preservou o manifesto repetível.

| Carga comparável | Inicial e reaproveitamento antes da matriz | Inicial e reaproveitamento no fechamento |
|---|---|---|
| Core Make 112 | 14.159,096 / 176,928 ms com processo | 21.861,046 / 257,509 ms com processo |
| RTL Make 74 elegíveis | 5.192,860 / 35,270 ms internos | 7.795,850 / 52,188 ms internos |

Os tempos são amostras de duas execuções e incluem concorrência
distinta. O caminho histórico de 12C completou split, single, realC
e classes. O replay inicial de 13 completou os controles de manifesto
e execução. As sondas ficam restritas a esses reprodutores.

A regressão histórica preservou M19 62/62, semântica, PP,
link gc0–gc3, VM, HRB, compatibilidade, armazenamento, distribuição
e recuperação. A adoção do roteiro histórico obteve 12/12.
Em contrib, preservou 15 aceitos, 58 recusados e 1 excluído
entre 74 descritores. O universo anterior de 301 permanece em
seu histórico. [Evidência de regressão](results/regression.json)

## Reproduzir

Na raiz do checkout, com Harbour e hbmk2 já construídos:

```bash
lab=experiments/upstream-intelligence/86-90-explicit-types
"$lab/reproduce.sh" check
out=$(mktemp -d /tmp/hbci-types.XXXXXXXX)
"$lab/reproduce.sh" all > "$out/matrix.json"
"$lab/bindings.sh" > "$out/bindings.json"
```

O modo `all` precisa criar namespaces. Consulte [falhas iniciais,
origem e fontes](DECISIONS.md) para as correções e limites.

A regressão histórica pode ser reproduzida com o lançador congelado e
rede isolada. A montagem da SPEC histórica atende à conferência do
lançador de 80E no checkout atual.

```bash
up="$PWD/experiments/upstream-intelligence"
old="$up/80a-80e-authority"
bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
    --ro-bind "$old/SPEC.md" "$PWD/SPIKE-MAIN.md" "$old/reproduce.sh" current
for mode in historical all; do
    bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
        "$old/history.sh" "$mode"
done
```

## Continuidade reservada após 90

| Etapa futura | Base verificável | Primeiro elo ainda ausente |
|---|---|---|
| 91 | Aridade intrínseca e distinção pré-emissão entre NIL e lacuna em chamada direta. | Ocorrência e provedor com ordem de avaliação e evidência de avaliação única. |
| 92 | Retorno divergente observado por consumidor e recusa de verificação estática. | Ligação de cada retorno normal, saída por erro e estado anterior à interface efetiva. |
| 93 | Setter de `VAR AS NUMERIC` recusou texto e preservou o valor da instância. | Registro e implementação efetivos por classe, herança e ponto de mutação. |
| 94 | Contradição de origem PP e troca de archive documentadas, além de conversão explícita observada. | Identidade e cobertura de alvos indiretos, escape, callbacks e relações entre produtos. |
| 95 | Reprodutor, leitor temporário, cliente de processo e paridade legada dentro das receitas. | Sessão de descoberta independente e validação em projeto reservado, com custos comparáveis. |

Manter o laboratório como fonte de evidências consultáveis. A eventual
exportação de identidade de declaração e origem, posição de expressão
antes da otimização e eventos de seleção por sessão exigiria revisão
de Diego. Nenhum contrato foi desenhado. Etapa 91 não iniciada.
