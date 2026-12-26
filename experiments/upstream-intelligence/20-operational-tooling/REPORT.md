# Relatório do Marco 20 · hbci 0.1

O hbci está apto para uso experimental pelo Codex em Linux x86-64 com
GCC. O fluxo demonstrado instala um prefixo privado, prepara um projeto
externo, indexa unidades relacionadas, consulta em outros processos,
detecta uma edição, reaproveita unidades independentes, abre um snapshot
anterior e desinstala. A instalação de teste foi removida. O mesmo
runtime indexou o checkout Harbour Core por referência.

A distribuição reúne observador, validador, SQLite e interface. O
compilador oficial `4b1fbdf964b8520ccd3a03d710512e50df682f53` continua
sendo a autoridade semântica. O instalador valida essa base, as
dependências e as tabelas Bison. O Make revisado fornece receitas reais.
A CLI conserva coletas diretas e replays como evidências distintas. A
persistência usa gerações por receita e publicação transacional de
snapshots. A integração C e de link é opcional e guarda a seleção
com o contexto explícito. [Arquitetura](ARCHITECTURE.md) · [Contrato](CONTRACT.md)

## Escala observada

| Perfil | Descobertos | Elegíveis / selecionados | Aceitos | Coletados / reutilizados | Recusados | Excluídos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recorte direto do Marco 19 | 62 | 62 | 62 | 62 / 0 | 0 | 0 |
| Make RTL | 112 | 74 | 74 | 74 / 0 | 0 | 38 |
| Make Core | 112 | 112 | 112 | 38 / 74 | 0 | 0 |

A descoberta Core cobriu RTL, Debug, VM, HBExtern, RDD, HBSIX e os RDDs
Harbour de USRRDD. O perfil RTL deixa os 38 PRGs dos demais módulos
Core fora da seleção. O universo descoberto é `src/`. Ferramentas
auxiliares, testes e contribuições pertencem a outros universos.
O Make de Core registrou 148 invocações para os alvos selecionados,
com geração C para todos os PRGs e objetos e depfiles nos alvos
amostrados. A sondagem local de `hbmk2 -traceonly -run-` registrou
comandos planejados de Harbour, C e linker. A evidência de hbmk2
permanece uma sondagem de planejamento.

| Fatos observados | Recorte 19 | RTL | Core |
| --- | ---: | ---: | ---: |
| Declarações de variáveis | 1.556 | 1.896 | 3.137 |
| Rotinas e escopos | 937 | 1.154 | 1.885 |
| Referências de variáveis | 6.749 | 8.100 | 12.854 |
| Chamadas e tomadas de referência | 3.195 | 3.995 | 6.289 |
| Capturas | 17 | 25 | 276 |
| Dependências físicas por geração | 208 | 248 | 395 |

A mensagem SETTLE tem duas ocorrências em `tgetlist.prg`. Alert tem
dois usos de `hb_ColorIndex` e dois de `hb_gtAlert` no recorte. O ensaio
selecionou os provedores C correspondentes. A conclusão consolidada
indicou `implementation_c_proven`, com o estado Harbour preservado.
A criação de um `hbapi.h` prioritário desatualizou o contexto C/link.
Os fatos Harbour continuaram disponíveis e o snapshot histórico
conservou a prova anterior. O SQLite ocupou cerca de 44,6 MiB com os
três perfis e as evidências desse ensaio. [Medições operacionais](results/operational.json)

## Validação

- A instalação foi executada em prefixo vazio e reaproveitada na
  segunda invocação. A fixture de três PRGs ficou fora da instalação e
  do checkout. O runtime instalável carrega somente o seu pacote.
- A CLI distinguiu duas STATICs homônimas, chamada e tomada de
  referência, variável capturada, inclusão compartilhada, destino
  adiado e consulta vazia.
- Testados perfis ambíguos, mudanças de PRG e CH, troca de HEAD, remoção e
  movimentação, recusa de compilação, atualização concorrente, saída de
  processo durante publicação, banco incompatível, corrupção e limpeza.
  `integrity_check` e `foreign_key_check` passaram.
- Os gabaritos dos Marcos 18B/19 passaram com o observador otimizado.
  Incluíram 18 receitas em paridade, ordem de archives, C embutido,
  recursão cruzada, transporte inválido, gerações e seleções de linker.
- Duas instalações limpas reproduziram os inventários de fatos e as
  conclusões lógicas da bateria instalada. [Repetição](results/reproducibility.json)
- A primeira integração detectou incompatibilidade entre as chaves
  inteiras em memória e suas chaves JSON. O importador usa o tipo de
  cada fase. Nas receitas Make fora do RTL, a ausência de `-gcN` usa o
  modo compacto oficial e passa pela checagem da modalidade emitida.

[Gabaritos](GABARITOS.md) · [Histórico e paridade](results/historical.json)

## Desempenho

A amostragem de `gprof` no observador original atribuiu entre 94% e 100%
do tempo próprio amostrado dos cinco casos às rotinas dominadas pelas
operações da lista de sites de tokens. O observador consolidado usa uma
tabela hash por identidade nativa para esse conjunto. Os selos, fluxos
e produtos foram idênticos em três repetições por variante e unidade.
[Perfil de CPU anterior](results/profile.json)

| PRG | Oficial, ms | Anterior desligado, ms | Novo desligado, ms | Anterior ligado, ms | Novo ligado, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| tbrowse | 41,1 | 42,1 | 39,7 | 1.591,2 | 53,5 |
| tget | 29,8 | 30,6 | 30,0 | 1.174,0 | 40,2 |
| listbox | 19,4 | 19,8 | 19,9 | 699,4 | 27,7 |
| tgetlist | 16,3 | 18,7 | 17,0 | 449,1 | 23,0 |
| tscalar | 8,0 | 8,2 | 8,0 | 380,2 | 13,0 |

A redução do tempo instrumentado ficou entre 19× e 30× nesses casos.
Ler o fluxo de 0,73 a 1,77 MB consumiu 0,10 a 0,28 ms em cache. A
validação Python ficou entre 72 e 185 ms depois da otimização. A
persistência, incluindo SQL e revalidação de entradas depois do decode,
ficou entre 12 e 36 ms na rodada operacional. A serialização em C está
incluída na coleta instrumentada. O perfil atribuiu o tempo dominante
às tabelas auxiliares e teve resolução de 10 ms. Transporte integral
de documentos e validação são os custos remanescentes mais visíveis
nesses cinco PRGs. [Dados pareados](results/benchmark.json)

As consultas comuns a relações usam contagem e página em SQL. Filtros
por identidade candidata e projeções de proveniência podem percorrer
mais registros. A revalidação física compartilha hashes por passagem.
As consultas por processo na fixture levaram cerca de 53 a 60 ms com
inicialização, leitura e serialização. Consultar o link de Alert
acrescentou a revalidação de GCC e GNU ld e levou 208 a 214 ms.

A consulta de dois usos de `hb_ColorIndex` no mesmo recorte produziu
1.174 bytes no Marco 19 e 1.019 bytes na CLI padrão do hbci. A variante
`--details` do hbci produziu 6.572 bytes. A publicação dos perfis,
descontada a preparação das receitas, levou 2,73 s no recorte 19,
3,31 s no RTL e 1,76 s na ampliação com reaproveitamento.
[Respostas e tempos](results/operational.json)

## Fronteiras e prontidão

A cobertura permanece parcial, mesmo com todos os PRGs Core elegíveis
aceitos. Casos de PP sem origem física única, escopos ou mensagens
incompletos e despacho dependente de execução podem exigir leitura do
fonte. Fatos sobre registro de classe ficam no nível observado pelo
compilador. O C/link demonstrado usa ELF x86-64, GCC, Clang e GNU ld,
com bibliotecas previamente disponíveis e entradas delimitadas. Há
evidência de seleção estática no cenário executado. A configuração que
gerou bibliotecas históricas, o despacho em execução, outros formatos
de objeto, receitas arbitrárias e a execução completa do hbmk2
permanecem em aberto.

O instalador fixa a revisão oficial. O Make aceita o subconjunto
revisado de regras e de opções. Perfis diretos exigem seleção explícita
e refletem o compilador instalado. A leitura atual pode perder validade
após a checagem se outra aplicação editar o filesystem. Uma atualização
interrompida pode deixar produtos órfãos na área privada, recuperáveis
por manutenção. O esquema SQLite 200 tem procedimento de reconstrução.
O cache de releases permanece no prefixo até desinstalar.

Para uma próxima etapa, vale medir armazenamento deduplicado de
documentos, paginar as projeções nativas mais pesadas, ampliar captura
de Make e hbmk2 por fronteiras observadas e estender os gabaritos de
despacho ao que o compilador consegue provar.

## Reprodução e histórico

```bash
LAB=experiments/upstream-intelligence/20-operational-tooling
"$LAB/reproduce.sh" --full
"$LAB/reproduce.sh" --historical
"$LAB/reproduce.sh" --benchmark
"$LAB/reproduce.sh" --reproducibility
```

A reprodução prepara e remove áreas privadas em `/tmp`.
Para adoção posterior, siga [INSTALL.md](INSTALL.md) e
[AGENTS-HBCI.md](AGENTS-HBCI.md).

- Base publicada do Marco 19 `377ca774ee622113d39882cb7e298a3ce5a40b97`.
  [Commit](https://github.com/diegopego/harbour-core/commit/377ca774ee622113d39882cb7e298a3ce5a40b97)
- Especificação operacional `1a91d95da3dab0ce778c352509ea622d8946bd90`.
  [Commit](https://github.com/diegopego/harbour-core/commit/1a91d95da3dab0ce778c352509ea622d8946bd90)
- SHA da implementação validada `fded0d4d5fd8fdeca4c49e8e1ef05687700a203e`.
  [Commit](https://github.com/diegopego/harbour-core/commit/fded0d4d5fd8fdeca4c49e8e1ef05687700a203e)
  · [Reprodutor](https://github.com/diegopego/harbour-core/blob/fded0d4d5fd8fdeca4c49e8e1ef05687700a203e/experiments/upstream-intelligence/20-operational-tooling/reproduce.sh)
- O commit de evidências acrescenta este relatório e os dados da
  validação. [Branch no fork](https://github.com/diegopego/harbour-core/tree/experiment/upstream-20-operational-tooling)
