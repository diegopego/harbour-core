# Relatório do Ciclo 1 · HBCI 0.2.0

O HBCI abre projetos Harbour reais no checkout e em diretórios externos.
O programador pode inventariar descritores, selecionar um HBP revisado,
consultar o plano do hbmk2, localizar definições e chamadas, navegar por
dependências e reindexar após editar PRGs ou CHs. Perfis e snapshots têm
identidades próprias. Uma aplicação externa com dois módulos e dois
perfis reproduziu a seleção e a reindexação sem edição de metadados
internos. [Roteiro de cinco minutos](../hbci/examples/PROJETO-EXTERNO.md)

A escolha técnica foi usar o hbmk2 local para planejar e o compilador
Harbour observado para executar e validar a invocação por unidade.
A lista de arquivos e a aceitação de opções vêm das ferramentas
oficiais. A CLI mantém distintos o plano de execução agrupado, o argv
do replay validado, a declaração candidata e a prova de link. O
inventário passivo é independente da configuração. Para receitas fora
do subconjunto revisado, a CLI produz uma recusa ou permite iniciar um
perfil direto explicitamente. [Contrato](../hbci/CONTRACT.md)

## Aceite das cinco etapas

| Etapa e pergunta | Estado | Implementação | Gabarito e evidência | Limite |
|---|---|---|---|---|
| 21 · A ferramenta permanente preserva o Core e descobre famílias? | Demonstrada | Instalador, `doctor --inventory`, `inventory` | Core 112/112 e consultas do Marco 20. [Dados](results/21.json) | Git enumera rastreados e novos não ignorados. Artefatos ignorados ficaram fora do universo principal. |
| 22 · Quais receitas o hbmk2 consegue expor? | Demonstrada | `init --hbp`, rastreio oficial, replay e fingerprints | Hbnf 99/99. Hbtip 17/18. HBC alterado invalidou o perfil. HBP com plugin foi recusado. [Dados](results/22.json) | Encqp muda a emissão via pragma. A recusa protege a validação herdada. |
| 23 · Há catálogos de bibliotecas e prova de dependência configurada? | Demonstrada | `index-projects`, `packages` e perfis independentes | 74 HBPs de contrib no lote. Hbnf, hbmisc e hbhttpd com consultas positivas. Hbnf e hbunix observados em perfis consumidores. [Dados](results/23.json) | Gate conservador, dependências fornecidas explicitamente e recorte Harbour/PRG. Uma configuração HBC observada não prova seleção de archive. |
| 24 · A CLI serve para utilitários, testes e exemplos? | Demonstrada | Perfis HBP e diretos, consultas inversas e impacto por CH | Hbtest, hbi18n, exemplos TIP, testes de classes e reserva hbblink. [Rodada inicial](results/24-first.json) · [Bateria](results/24.json) | A receita HBP de hbmk2 foi recusada. O PRG isolado foi aceito com opções diretas. |
| 25 · A operação externa mantém atualidade e histórico? | Demonstrada | Roteiro, consulta em processos separados e publicação atômica do plano com o snapshot | PRG, CH, HBC, renomeação, remoção, órfão, ambiguidade e três áreas limpas com projeções iguais. [Dados](results/25.json) | Revisão de configuração invalida conservadoramente a receita do perfil. |

## Base, denominadores e fronteiras da prova

A base aprovada é `a392eeaca4aaf1228b682b391ded2b0fb2faf730`. A
implementação do Marco 20 está em `fded0d4d5fd8fdeca4c49e8e1ef05687700a203e`.
O observador ainda usa `harbour/core 4b1fbdf964b8520ccd3a03d710512e50df682f53`.
A identidade e o conteúdo das entradas da receita são registrados no
índice. A configuração declarada pelo operador, GPT-6.2 Sol, Medium,
Standard e sem subagentes, consta separadamente do que foi medido.
[Marco 20 aprovado](https://github.com/diegopego/harbour-core/tree/a392eeaca4aaf1228b682b391ded2b0fb2faf730/experiments/upstream-intelligence/20-operational-tooling)

| Família física | PRG | CH | HBP | HBC | HBM | C | H |
|---|---:|---:|---:|---:|---:|---:|---:|
| src | 112 | 0 | 0 | 0 | 0 | 572 | 34 |
| include | 0 | 59 | 0 | 0 | 0 | 3 | 71 |
| contrib | 302 | 74 | 74 | 67 | 5 | 401 | 35 |
| contrib/testes-e-exemplos | 317 | 0 | 9 | 0 | 55 | 1 | 0 |
| utils | 15 | 3 | 3 | 0 | 2 | 1 | 1 |
| utils/testes-e-exemplos | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| tests | 268 | 2 | 4 | 0 | 1 | 5 | 2 |
| extras | 18 | 5 | 15 | 9 | 0 | 5 | 1 |
| extras/testes-e-exemplos | 11 | 0 | 0 | 0 | 6 | 0 | 0 |

Inventário da etapa 21. Excluídos por classificação 383 arquivos
vendorizados e 137 de experimentos nas extensões medidas. Os caminhos
gerados já ignorados pelo Git ficaram fora da enumeração, incluindo
`bin/linux`, `lib/linux` e `include/hbverbld.h`. O reprodutor do
inventário fornece total por extensão, grupos e razões. A tabela física
pode mudar com novos exemplos versionados na árvore de experimentos
sem alterar as famílias oficiais. [Inventário estruturado](results/21.json)

| Projeto ou perfil | PRGs descobertos | Elegíveis | Selecionados | Tentados | Aceitos | Recusados | Excluídos | Reutilizados |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Marco 19 direto | 62 | 62 | 62 | 62 | 62 | 0 | 0 | 0 |
| Make RTL | 112 | 74 | 74 | 74 | 74 | 0 | 38 | 0 |
| Make Core após RTL | 112 | 112 | 112 | 38 | 112 | 0 | 0 | 74 |
| Lote inicial de contrib | 301 | 146 | 146 | 146 | 146 | 0 | 155 | 0 |
| Hbnf explícito, área da etapa 22 | 99 | 99 | 99 | 99 | 99 | 0 | 0 | 0 |
| Hbtip com hbunix e hbssl | 18 | 18 | 18 | 18 | 17 | 1 | 0 | 0 |
| Hbhttpd com hbssl | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 |
| Hbmisc explícito | 12 | 12 | 12 | 12 | 12 | 0 | 0 | 0 |
| Hbtest e hbi18n, separados | 14 | 14 | 14 | 14 | 14 | 0 | 0 | 0 |
| Hbmk2, perfil direto | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| Cls, clasinh, dupvars, separados | 3 | 3 | 3 | 3 | 2 | 1 | 0 | 0 |
| Exemplos TIP, separados | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 |
| Reserva hbblink e três testes | 4 | 4 | 4 | 4 | 4 | 0 | 0 | 0 |
| Aplicação externa standard | 3 | 2 | 2 | 2 | 2 | 0 | 1 | 0 |
| Aplicação externa audit | 3 | 2 | 2 | 2 | 2 | 0 | 1 | 0 |

As linhas não somam uma cobertura global. O mesmo PRG pode aparecer em
diversas receitas. No lote inicial, 14 dos 74 HBPs aceitaram PRGs,
59 foram recusados antes de selecionar unidades e um HBP de reserva
foi excluído. Das 59 recusas, 51 ocorreram por descritores fora da sintaxe ou
da ação admissível, cinco planos sem PRG e três buscas incompletas de
HBC. Os cinco planos sem PRG abrangem casos de bibliotecas puramente
nativas que ainda podem ter HBX. O lote conservou todos os caminhos e
razões. Reapresentar as dependências nos perfis isolados de hbtip e
hbhttpd avançou as duas investigações. [Matriz completa](results/23.json)

O Core abriu 52 CHs físicos em 268 participações de unidade e perfil.
Os 395 documentos dependentes publicados incluem outros tipos físicos.
A soma do lote é de 39 CHs distintos dentro de cada perfil, com 77
participações. Um CH compartilhado pode repetir-se na soma de perfis.
No exemplo externo, a edição do CH reindexou somente o PRG que o abriu.

Nos cinco gabaritos de definição de rotina houve cinco acertos
(hbnf, hbmisc, hbhttpd, hbtest e hbblink). A inversa de hbtest e o
controle externo em inicialização LOCAL acertaram seus respectivos
papéis de chamada. O controle `? ft_GCD(...)` omitiu uma localização
esperada por falta de origem física. O observador registrou o símbolo,
mas a CLI manteve a consulta posicional vazia. O caso encqp registrou
uma recusa de emissão e dupvars registrou uma recusa de fonte E0003.
A chamada a ft_GCD no perfil externo ficou sem conclusão de provedor.
Os controles de colisão e posição não produziram falso vínculo,
duplicação ou erro de papel. O recorte amostral não mede taxa de
erro global. [Gabaritos](GABARITOS.md)

A reserva inicial abriu hbblink 1/1 e clsdata, clsscope e clsccast 3/3
em processos separados. Confirmou BliDbgHan em blinker.prg:87.
Clsdata não abriu CH e clsscope e clsccast abriram hbclass.ch.
Uma sondagem anterior de planejamento de hbblink apenas viu a linha
Harbour, antes da coleta reservada. [Primeira tentativa](results/24-first.json)

## Registros de atualidade e reprodução

```bash
LAB=experiments/upstream-intelligence/21-25-projects
"$LAB/reproduce.sh" 21
"$LAB/reproduce.sh" 22
"$LAB/reproduce.sh" 23
"$LAB/reproduce.sh" 24-reserved
"$LAB/reproduce.sh" 24
"$LAB/reproduce.sh" 25
"$LAB/reproduce.sh" historical
```

O Make Core reproduziu os 112 PRGs da base sem diferença nas contagens
canônicas. Foram 3.137 declarações de variáveis, 1.885 rotinas e escopos,
12.854 referências, 6.289 relações, 276 capturas e 395 dependências.
O oráculo instalado comparou homônimos, capturas, mudanças de PRG/CH,
perfil ambíguo, história, concorrência, interrupção, recuperação SQLite
e provas C de Alert. O histórico dos Marcos 18B/19 repetiu 18 receitas
de paridade com os componentes do observador bit a bit iguais aos
promovidos. A primeira passagem de fechamento detectou incompatibilidade
da interface interna usada no oráculo de interrupção e nome de
diretório histórico incorreto. Os dois foram corrigidos e as baterias
passaram. [Regressões](results/25.json)

Três áreas externas limpas reproduziram as posições, os papéis, o
estado de resolução, as contagens e o digest HBC. O índice de dois
perfis, edições e histórico ocupou 368.640 bytes. Na terceira rodada,
a inversa de Combine produziu 727 bytes em 68,4 ms numa chamada nova
de processo. São medidas pontuais da CLI com estado local e cache de
filesystem sem controle. O Core com os três perfis e os contextos
nativos ocupou 46.792.704 bytes. A publicação do Core reaproveitou
74 gerações e levou 1,87 s com a área de estado já populada pelo RTL.
O tempo exclui a preparação de receitas. [Medições](results/25.json)

Atualizar sem mudanças reaproveitou dois PRGs e conservou o snapshot.
Editar worker.prg recolheu apenas worker.prg. Editar app.ch recolheu
apenas main.prg. Alterar appopts.hbc recolheu ambos porque o digest da
receita foi compartilhado. Renomear o PRG e atualizar o HBP moveu a
definição, e removê-lo retirou a definição da visão corrente. A chamada
ficou explicitamente sem declaração observada. O snapshot inicial
preservou a localização anterior. O bloco Bash do roteiro foi executado
como publicado e gerou 16 respostas JSON válidas. As duas verificações de integridade
SQLite passaram. A instalação de usuário preexistente, material
ignorado, branches anteriores e fontes oficiais foram preservados.

## Histórico e próxima revisão

- 21 · [Consolidação e inventário](https://github.com/diegopego/harbour-core/commit/e1c744a172c387a6e65898e36b33d7e31c893457)
- 22 · [Captura de receitas e replay](https://github.com/diegopego/harbour-core/commit/64813c03464ecfa279ad13eb92ef041c54bfa34e)
- 23 · [Lote e relações com pacotes](https://github.com/diegopego/harbour-core/commit/ff09c1c42cfceb7c0f940cea69f070a1f9e9ec3d)
- 24 · [Utilitários e reserva](https://github.com/diegopego/harbour-core/commit/8c12ddb7302948978fc1b4ae9513cfa05da88b15)
- 25 · [Aplicação externa e regressões](https://github.com/diegopego/harbour-core/commit/f88d61d9ac02ec15025542a6dcac7844d120957d)

[Implementação permanente](https://github.com/diegopego/harbour-core/tree/f88d61d9ac02ec15025542a6dcac7844d120957d/experiments/upstream-intelligence/hbci)
· [Testes do ciclo](https://github.com/diegopego/harbour-core/tree/f88d61d9ac02ec15025542a6dcac7844d120957d/experiments/upstream-intelligence/hbci/tests)
· [Resultados estruturados](https://github.com/diegopego/harbour-core/tree/f88d61d9ac02ec15025542a6dcac7844d120957d/experiments/upstream-intelligence/21-25-projects/results)

Para a próxima revisão, os dois casos com evidência mais direta são a
localização perdida em uma chamada cuja expressão passa por `?` e a
invalidação quando um CH prioritário aparece. A precedência de includes
e as abstenções de proveniência teriam controles reais já preparados
por este ciclo. A validação de modo C alterado no fonte merece um
gabarito próprio antes que se flexibilize a recusa atual. O Ciclo 2
permanece pendente de autorização.
