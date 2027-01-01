# Usando HBCI com Codex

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

## S3 · HBCI 0.17.0

Use o [guia de evidência nativa](NATIVE-EVIDENCE.md). A prova de
seleção exige o perfil --native-evidence, build explícito, resposta
hbci.product-provider 3, referência externa e guarda de automação.
Estado 2 e banco 201 requerem área nova. As orientações anteriores de
link por observe-link, linker_selected, contexto de usos e produto 1
ou 2 descrevem o histórico. Planos sem eventos são exploratórios.

## N6 · HBCI 0.16.1, ABI 16

[Construção, CLI e cliente Harbour](PRODUCT-PROVIDER.md) e [pergunta neutra](../native-product-provider/PROMPT.md). Seleção estática no produto indicado. Usar somente com HBP confiável e revisado.

## N4 · ABI 15

[Instalação, consulta de chamadas e cliente Harbour](CALL-RELATIONS.md) ·
[Pergunta neutra](../native-call-relations/DISCOVERY.md). Reindexe em
novo estado. As projeções anteriores mantêm seus limites.

## N3 · ABI 14

Use a [consulta instalada e o cliente Harbour](EXPRESSION-ORIGIN.md) para
seguir um identificador na posição física e a [prévia](RENAME-PREVIEW.md)
para revisar um novo nome de parâmetro ou LOCAL. [Pergunta de descoberta](../native-expressions/DISCOVERY.md).
As seções anteriores à ABI 14 são históricas.

## 80J · ABI 10

No perfil intl, quais rotinas do utilitário contêm chamadas físicas a hb_FNameExtSetDef? Cite linhas e limites da cobertura sem executar o programa.

[Preparação, exemplo testado, resultado e custo](../80f-80j-native-authority/USAGE.md). A consulta é estática e parcial. A VM privada e a coleta de declarações não integram a instalação. Permanecem bloqueados registro de classes, fluxo, efeitos e edição.

## Vigente após 80E

Pergunta para Codex — No perfil intl, em quais linhas e rotinas o compilador observou chamadas físicas de Len em hbi18n.prg? Registre limites de cobertura sem executar o aplicativo.

[Preparação, três interfaces e limites](../80a-80e-authority/USAGE.md). A auditoria de Len mantém cinco sítios e cobertura parcial. Exemplos anteriores de rename, classes, fields, efeitos, fluxo e candidatos de despacho são históricos. Essas capacidades dependentes foram retiradas ou retornam lacunas. Permanecem mensagens observadas, sessões explícitas, vínculos e grafo de chamadas. Esta ressalva prevalece sobre o texto anterior abaixo.

1. Registre `hbci version`, raiz, base de estado e perfil. Use um perfil
   explícito se houver mais de um. Confira `status --details` e atualize
   se o snapshot estiver desatualizado. Registre recusas.
2. Use `functions` ou `classes` por unidade quando ainda não souber o
   nome. Use `uses`, `callers`, `definition --at` e `references --id`
   para seguir ocorrências. Preserve as identidades opacas e o snapshot.
3. Para headers, use `includes`, `impact --header` e `pp-impact`.
   Consulte `pp-calls` para chamadas cuja origem física é indireta.
4. Diferencie associação do compilador, candidato no recorte, evidência
   de link, observação da fixture e hipótese. Uma resposta vazia mantém
   a cobertura declarada. Confirme no fonte antes de propor uma edição.
5. Mantenha a execução dinâmica restrita às fixtures distribuídas e
   solicite habilitação explícita para o ensaio. Atualização normal do
   índice não roda a aplicação. Preserve a revisão e o perfil nas
   respostas ao usuário.

[Guia de adoção](ADOPTION.md) · [Instalação e remoção](INSTALL.md)

## Exercício de proveniência

> No perfil do projeto, localize as duas chamadas de ReservedLeaf no
> bloco aninhado do exercício do Ciclo 6. Confira cada posição física
> com a CLI instalada e reúna os offsets finais por ID, com o snapshot
> e o primeiro elo ausente. Explique o diagnóstico se eu abrir um ID
> pelo outro perfil. Use somente os fatos da coleta.

No relatório, separe o evento de emissão, o P-code final, o produto C,
a seleção nativa e a observação de execução. Para páginas sucessivas,
fixe o snapshot. Para retomar depois de uma edição, use `update` e faça
a busca por coordenada novamente. Preserve IDs antigos para consultas
históricas. O gabarito automatizado fica em
`46-50-provenance/reproduce.sh provenance`.

## Manutenção pelo grafo de chamadas

> No perfil app, siga os chamados de Walk e os chamadores de Common
> até cinco níveis. Identifique chamadas repetidas e expansões de CH
> com os respectivos IDs. Se eu mover Common para outro PRG, compare
> o snapshot anterior e o atual e indique quais referências precisam de
> prova de link. Registre perfil, limites e evidências em cada resposta.

O [guia da CLI](ADOPTION.md) e o
[cliente Harbour](../51-55-calls/HARBOUR.md) usam essas mesmas perguntas.
A [sessão independente](../51-55-calls/DISCOVERY.md) tem entrada própria.

## Origens e consumidores de valores

> No perfil app, use a interface instalada do HBCI para descobrir as
> origens da expressão a + 20 de Main e os consumidores da escrita de b.
> Siga os IDs de ocorrência de MyFunc e MyFunc1. Diga onde o compilador
> estabelece a ligação e onde há apenas um provedor candidato. Depois de
> mudar somente leaf.prg, compare o snapshot anterior e o corrente.
> Mostre as origens possíveis de X em Branches e o primeiro elo sem prova
> quando a folha falta ou X é dinâmico. Separe a observação 22 do percurso
> estático.

Use `value-flow --name Main` para listar os nós. Continue com `--value`
e a direção escolhida. A [receita e os gabaritos do Ciclo 8](../56-60-values/REPORT.md)
usam o mesmo programa de três PRGs.

## Efeitos e identidade

> No perfil fx, identifique rotinas que podem alterar X em Main, argumentos modificados em Change, valores possivelmente compartilhados em Shared, estado que escapa de Counter, estado externo de Scopes e lacunas de FlowUnknown. Justifique cada conclusão com snapshot, ocorrência e caminho.

[Preparação, exemplos equivalentes e limites](../61-65-effects/USAGE.md). Trate identidades de alocação como abstratas e confira gaps mesmo ao filtrar escritas.

## Despacho e impacto

> Para Result, quais ocorrências podem alcançar a implementação herdada, qual corpo foi observado na sessão fornecida e quais mudanças chegaram ao chamador? Explique de quais declarações veio o identificador gerado e indique a primeira lacuna por caminho.

Use o [perfil dispatch do guia](../66-70-dispatch/USAGE.md). Preserve candidatos e cláusulas de confiança. Nunca execute a aplicação indexada para preencher lacunas.

## Proposta por declaração física

> No perfil rtl11, quais bytes de Alert mudariam ao chamar seu terceiro parâmetro de cNormal? Compare com cColorHigh. Explique o destino de cada ocorrência e a primeira lacuna. Preserve o código e não execute a aplicação.

[Preparação e resposta conferida](../71-75-refactor/USAGE.md). Limite a conclusão a esse perfil.

## Auditoria seletiva

> No perfil intl, localize chamadas físicas de Len em hbi18n.prg. Quais ocorrências são distintas e que limitações impedem concluir cobertura total? Preserve os arquivos e não execute o aplicativo.

[Preparação](../76-80-diagnostics/SETUP.md) e [conferência](../76-80-diagnostics/USAGE.md). Compare IDs apenas no escopo declarado.
