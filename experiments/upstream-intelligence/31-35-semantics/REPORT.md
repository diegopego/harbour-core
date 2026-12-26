# HBCI 31–35 · Semântica de aplicações Harbour

## Decisão técnica

O HBCI 0.4.0 permite partir de uma instalação de método gerada pelo
pré-processador, seguir a referência nativa que selecionou a rotina
compilada e voltar às instalações que usam a mesma identidade. A consulta
identifica seletores homônimos, expõe caminhos candidatos pelas referências
a construtores de base e distingue um receptor com chamada nomeada de um
receptor opaco. Também apresenta escopos dinâmicos e operações sobre
campos e aliases, preservando os intervalos e as raízes recuperadas do PP.

O resultado é suficiente para preparar estudos de manutenção e conferir
uma edição isolada. Uma instalação compilada continua sendo código que
pode ser executado. Uma referência à rotina na instalação é uma decisão
nativa, enquanto uma relação entre um envio e uma instalação é candidata.
O índice não determina despacho, precedência de métodos da VM, alvo
dinâmico de MEMVAR nem a área aberta em execução.

Base aprovada `17c01c3fd8d48580b06b60c7ec2acbdff333a677`. A árvore do HBCI
e a pasta deste ciclo concentram as mudanças. A especificação da raiz é
idêntica à cópia do ciclo. O plano diretor, os experimentos anteriores,
o fonte oficial, a instalação do operador e os índices persistentes
foram preservados.

| Etapa | Estado | Prova | Limite |
|---|---|---|---|
| 31 | Demonstrada no recorte | Declaração e rotina de ReadModal, Core, linhas 78 e 146. New de TIPClient, implementação na linha 165. A mesma rotina é consultável em sentido inverso. | Visibilidade pode ficar como evidência de regra e expressão, sem flags constantes. Instalações manuais em clsdata são candidatas pelo quadro compilado. |
| 32 | Demonstrada no recorte | Derived conserva candidatos Speak de três classes. Inherited chega a RootBase por dois caminhos. O receptor desconhecido com uma única candidata continua com destino vazio. | Candidatos da unidade, com busca limitada. SELF, SUPER, acessores e DELEGATE podem produzir operações cujo despacho depende de execução. |
| 33 | Demonstrada no recorte | Exportação das decisões nativas de escopo e acesso, incluindo referências explícitas. Capturas e declaração lexical continuam navegáveis. | A existência e o valor de uma variável dinâmica são questões de execução. Variádicos, omissão e encaminhamento são controles de compilação, sem grafo de argumentos. |
| 34 | Demonstrada no recorte | FIRSTTABLE e SECONDTABLE, FIELD, aliases numéricos e calculados, M e MEMVAR, REPLACE em testes do Core. DOUBLE registra dois eventos em um intervalo. | Uma forma de alias observada não identifica um DBF. Macro e formas de área indiretas podem ficar sem origem única. |
| 35 | Demonstrada no recorte | Três edições privadas, antes e depois, com compilação, reindexação e projeções de vínculo comparadas. Primeiro gabarito reservado de IsOpen passou na linha 78. | O comportamento das aplicações e o vínculo de literais com campos exigem evidência independente. |

## Matriz de observação

| Família e perfil | Denominador | Evidência |
|---|---:|---|
| Receitas diretas de classe, Core, hbtip e tests | 5/5 PRGs aceitos | tgetlist, client, clsicast, clsdata e clsscope. A tentativa inicial de hbtip registrou ausência de hbssl.ch. |
| Fixtures privadas de classe, escopos e campos | 3/3 PRGs aceitos | Herança simples e múltipla, diamante, membro próprio e herdado, DATA e CLASSDATA, INLINE, captura lexical, escopo dinâmico e DOUBLE. |
| Receitas diretas de campo | 3/3 PRGs aceitos | alias, aliasrt e rddtst. Recorte inclui REPLACE e áreas calculadas. |
| Caso reservado após congelar o mecanismo | 1/1 PRG aceito | hbhttpd/log, membro IsOpen. |
| Lote contrib com HBCs adicionais | 226/301 PRGs aceitos, 226 tentados | 74 descritores, 75 PRGs excluídos pela admissibilidade do plano. Preservado o denominador do Ciclo 2. |
| Operacional Core | 112/112 aceitos | 74 reaproveitados do perfil RTL, 38 novas coletas. O recorte M19 separado aceitou 62/62. |

`classes` manteve separadas a referência ao construtor, a construção
observada, a instalação e a implementação. As regras de ACCESS e ASSIGN
podem gerar duas instalações ou nomes compostos. Os casos de visibilidade
ficam disponíveis via origem e flags numéricas quando o compilador as
preserva como constantes. INLINE pode ter instalação com bloco sem
rotina nomeada. `DELEGATE` passa por comandos de mensagem em hbclass.ch.
O resultado observado descreve a instalação gerada e conserva a fronteira
para a cadeia de receptores em execução.

Em `fields` o opcode qualifica o acesso aceito pelo gerador. Em
`variables` a declaração e a resolução de compilação são fatos separados.
Uma leitura de identificador não declarado conserva a decisão ambígua.
Os casos de aliases selecionados em execução, abreviações e área corrente
preservam essa distinção. As expressões utilizadas pelos testes foram
compiladas em prefixos e índices privados, sem abrir bases de dados.

## Estudos de manutenção

- **Core, Settle em tgetlist.** O vínculo da instalação com a rotina se
  manteve após a alteração. Dois envios emitidos foram reencontrados como candidatos nas linhas 163 e 206. A grafia na linha 184 exige conferir o perfil.
  A alteração não estabelece o destino desses envios em todos os contextos.
- **hbnf, nHold1 em gcd.** A declaração LOCAL e suas referências
  permaneceram nas mesmas linhas com a nova grafia. A projeção é
  evidência direta para uma edição lexical no recorte.
- **tests, Age em aliasrt.** Os acessos qualificados, implícitos e os
  gerados pelos comandos conservaram a projeção de operações. A edição
  experimental abrangeu também o literal de FieldPos e a grafia dos
  comentários. O vínculo do literal exige revisar a chamada e o esquema
  de dados. Uma troca real de nome depende ainda de migração da tabela.

Os três estudos preservaram a aceitação pelo compilador e reabriram o
snapshot anterior com a grafia original. Os testes confirmaram os bytes
dos fontes originais após cada estudo. O comportamento em execução
permaneceu indeterminado. A paridade byte a byte vale para o mesmo fonte
e a mesma receita, nas variantes do observador.

## Regressões e medições

A bateria cumulativa separou os oráculos históricos do Marco 20 e a
reexecução de suas 18 receitas com o observador corrente. Em ambos,
a referência oficial, o observador com captura desligada e o observador
com captura ligada emitiram os mesmos produtos e diagnósticos em cada
receita. As 16 receitas válidas também tiveram a mesma projeção de
declarações, referências físicas e capturas entre as duas versões. Duas
recusas são esperadas. O teste guarda hashes das projeções e produtos,
e os binários e o instrumentador efetivos de cada bateria. As
asserções operacionais e de projetos da CLI foram exercitadas com a
instalação corrente e são registradas separadamente.

| Componente | SHA-256 |
|---|---|
| Instrumentação histórica | `082484e1160c04242f3e79a65d1f8e56c77f0ea39f956cd4c3ee56430a24999d` |
| Observador histórico da bateria | `f90392dffe6d02fbf0cfd6c48623a12ac8a53e0a35f0d424e6425eb8866420dd` |
| Instrumentação corrente | `0b1443d80992b560643125f26d86476d97e06007c4b2a3e8fc34f1fa8b6c49d6` |
| Observador corrente da bateria | `49d3e559336249a8c31c5b679aefe93ec9d2c70a9f6ea28fe8890f6d3876d427` |
| Binário oficial de referência de ambas as baterias | `2a899f759963d3d70d8b77c7a7b3299600a712ee6137fdd21bfbd4533b1afd4d` |

A base oficial dos dois compiladores é
`4b1fbdf964b8520ccd3a03d710512e50df682f53`. O build de cada instalação
pode carregar caminhos privados e os testes registram seus hashes
efetivos em separado. A regressão PP inclui o caso ft_GCD em expressão
e LOCAL, classificação de origem, posições com tab e UTF-8, mudança
de CH, paridade e diretivas de emissão. As duas instalações limpas do
recorte central do PP coincidiram na projeção canônica. O lote revisão
abrangeu os projetos reservados, as transições por pragma e os HBCs
adicionais. As verificações 22 a 25 também passaram na árvore corrente.

| Medida comparável | Ciclo 2 | Ciclo 3 |
|---|---:|---:|
| Índice Core, bytes | 82.317.312 | 83.296.256 |
| tgetlist no recorte M19, bytes do fluxo | 1.370.073 | 1.387.465 |
| tgetlist, coleta, ms | 29,843 | 30,824 |
| tgetlist, ingestão, ms | 166,648 | 182,920 |
| M19, tempo de atualização, ms | 3.712,465 | 4.113,219 |
| RTL, tempo de atualização, ms | 4.298,135 | 4.404,955 |
| Core, tempo de atualização, ms | 2.251,289 | 2.236,179 |

O banco do Core cresceu 978.944 bytes, 1,19%. O Ciclo 1 tinha
46.792.704 bytes nesse cenário. O banco corrente retém 174 gerações e
1.247.397 eventos tipados, dos quais 15.794 descrevem receptores. A
consulta operacional compacta de hb_ColorIndex devolveu duas linhas em
1.021 bytes com tempo de processo de 77,106 ms. A consulta longa do
recorte PP devolveu sete linhas. As medições são pontuais, com cache de
filesystem sem controle e concorrência de testes. O crescimento medido
não mostrou impedimento que justificasse antecipar a etapa 42.

## Reprodução e continuidade

Na raiz do checkout, execute o reprodutor com `semantics`, `cumulative`,
`historical`, `operational`, `pp`, `pp-review`, `pp-compare`, `22`,
`23`, `24`, `24-reserved` ou `25`. Cada execução usa uma área privada.
Para exemplos de navegação, consulte a documentação da CLI instalada.
O resultado inclui o número de ocorrências da consulta e as omissões
observadas no perfil escolhido.

```bash
experiments/upstream-intelligence/31-35-semantics/reproduce.sh semantics
experiments/upstream-intelligence/31-35-semantics/reproduce.sh cumulative
experiments/upstream-intelligence/31-35-semantics/reproduce.sh pp-review
```

- [Resultados semânticos e estudos](results/semantics.json)
- [Receitas cumulativas](results/cumulative.json)
- [Operacional com identidade e medições](results/operational.json)
- [Regressão PP](results/pp.json) e [comparação em áreas limpas](results/pp-compare.json)
- [Revisão PP, paridade e lote contrib](results/pp-review.json)
- [Controles de projetos](results/project-regression.json)
- [Primeiras tentativas e ajustes](results/first-attempts.json)
- [Implementação](../hbci/hbci_runtime/) e [contrato da CLI](../hbci/CONTRACT.md)

Commits intermediários `70286e9d69` para a especificação e
`eef881ca7a` para observador, projeções e CLI. O commit de fechamento
reúne testes e evidências. O SHA remoto é conferido na resposta da
sessão, depois da publicação.

Para revisão futura, os consumidores dinâmicos e as áreas de execução
são os primeiros elos sem prova desta análise. A instrumentação preserva
escopo, leitura, escrita, endereçamento, quadro, origem e candidatos.
Cadeias de valores, propagação, aliases de armazenamento e contratos
continuam reservados às etapas futuras.

Diego declarou GPT-6.2 Sol, raciocínio Light, velocidade Standard e
execução sem subagentes. A ausência de subagentes foi verificada nesta
sessão. A configuração comercial exata, o nível de raciocínio, a
velocidade, o consumo de tokens e créditos e a duração total da sessão
não foram disponibilizados para conferência. Os tempos registrados são
medições locais das operações.
