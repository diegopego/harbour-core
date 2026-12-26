# Contrato JSON do hbci 0.1

Uma execução normal emite um objeto JSON. Sucesso de operação usa código
0, inclusive abstenção, ambiguidade, snapshot antigo, consulta vazia e
índice parcialmente coletado. Erro de sintaxe da CLI usa 2, configuração
ou operação inválida usa 3, erro SQLite usa 4 e interrupção usa 130.
Erros saem por stderr. `doctor --integrity` executa a verificação do banco
do projeto. `version` identifica a revisão oficial do compilador e o release.

A consulta traz `state` (`current`, `stale`, `historical` ou `unknown`),
`coverage`, `snapshot`, `summary`, `observed`, `rows` e `next_offset`
quando aplicáveis. Recusas e desatualização vão em `diagnostics`. A
contagem considera o filtro aplicado e o recorte observado. O índice
tem cobertura parcial. Uma inversa vazia descreve ausência de usos
observados na consulta. `impact` em snapshot desatualizado descreve
os últimos dados publicados com o estado `stale`.

A localização compacta é `[arquivo, linha, coluna, início, fim]`. Linha
e coluna têm base 1 em bytes. O intervalo tem base 0 e fim exclusivo.
`module` referencia o mapa compartilhado `modules`. Identidades
opacas pertencem ao índice e à geração publicada. Guarde o snapshot
para usá-las depois de uma atualização. Perfil nomeado e digest local
da receita são seletores distintos. Uma posição em CH pode aparecer
em mais de uma unidade. Uma busca ambígua devolve as opções. Use
`--unit`, `--recipe` ou um ID para refinar o contexto.

| Campo ou estado | Significado |
| --- | --- |
| `declaration_proven` | Declaração física e identidade registradas pelo compilador |
| `local_compiler` | Associação intramódulo comprovada |
| `external_candidate` | Uma rotina pública candidata observada |
| `external_ambiguous` | Duas ou mais candidatas públicas observadas |
| `external_unresolved` | Candidata pública ausente do recorte |
| `local_native_entry` | Entrada local emitida sem associação a uma rotina Harbour |
| `runtime_dependent` | Entrada adiada pelo compilador |
| `incomplete_origin` | Localização física insuficiente |
| `implementation_c_proven` | Definição C e evidência de objeto ou seleção de linker |
| `linker_selected` | Provedor selecionado em um contexto explícito |
| `stale`, `unknown` | Atualidade insuficiente ou visão indisponível |
| `historical` | Leitura explicitamente ancorada em snapshot anterior |

Cada relação possui `kind` (`call` ou `function_ref`), `state` da camada
Harbour e `conclusion` que integra a evidência disponível. Uma seleção C
pode coexistir com `external_unresolved` na fase Harbour. Consulte
`--build ID` para fixar o contexto de link. `build.state` tem os valores
`atual`, `desatualizado` e `histórico` na projeção do adaptador. Uma
seleção descreve a linkedição executada. Despacho em execução fica em
aberto. O argumento de registro de método pode estar ligado a um
destino, enquanto a classe do receptor e o destino do envio ficam
indeterminados.

`--details` abre receitas, evidência de origem e fases nativas em
comandos apropriados. Mantenha a página pequena ao consultar proveniência.
SQLite versão 200 requer reindexação de bancos anteriores. O hbci não
interpreta o esquema 190 como se pertencesse à versão atual.

## Evidência de projeto

- `inventory` enumera descritores passivamente.
- `builds --details` com `kind=hbmk2` expõe o trace de planejamento
  Linux/GCC, o binário identificado e o conteúdo e SHA-256 dos
  descritores copiados para revisão. O conjunto inclui candidatos à
  leitura. Os defines `HBMK_HAS_*` saem da receita planejada.
- `explain --unit UNIDADE --details` expõe a receita por PRG e, se
  validada, `provenance.compiler_invocation` com argv efetivo, cwd,
  saída e hashes dos produtos. O replay troca o destino das saídas e
  separa uma unidade de uma invocação originalmente agrupada, com
  verificação dos eventos e da emissão do compilador observado.
- `project_refusal` aparece no resumo quando a preparação do HBP é
  recusada antes de selecionar unidades. `status` preserva a causa
  em diagnósticos. Saídas de C e link no trace são planos do hbmk2.
  Dependências nativas e disponibilidade de archives exigem prova
  adicional. C, recursos e HBX ficam fora da coleta semântica PRG.
- O gate admite um subconjunto de dados e opções de compilação e
  descritores oficiais revisados por hash. Plugins, comandos, sintaxes
  fora do recorte e configurações automáticas externas geram recusa.
  A preparação usa cópias individuais dos descritores, links para
  entradas locais e ambiente restrito. A função de gate só decide
  admissibilidade da entrada. O hbmk2 continua decidindo condições,
  precedências, fontes, includes e opções.

`packages` retorna conclusão `hbmk2_configuration` para o caminho e a
revisão do HBC que o trace informou processar nesse perfil. A seleção
efetiva de provedor continua dependente do linker. Perfis e raízes
mantêm seus catálogos separados. Uma chamada externa sem declaração
no perfil do consumidor pode coexistir com o HBC processado e uma
declaração pública no perfil da biblioteca.

Os resumos de indexação registram `attempted` para coletas tentadas,
`ch_physical` para CHs distintos e `ch_participations` para pares
geração–CH. `processed` inclui receitas submetidas à avaliação,
inclusive reaproveitadas. Uma recusa anterior à seleção aparece
no nível do projeto.
