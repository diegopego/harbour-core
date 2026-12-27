# HBCI · Ciclo 5 · Distribuição, desempenho e adoção

O candidato HBCI 0.5.0 pode ser instalado em um prefixo privado a partir
de um pacote Linux x86-64 produzido localmente. Um perfil PRG/CH pode
indexar uma aplicação sem ter o checkout produtor. O primeiro trabalho
recomendado a Diego é revisar os chamadores de uma função estática em
um utilitário conhecido, acompanhar uma edição e reindexar. Use as
coordenadas, o perfil e o snapshot para confirmar a alteração no fonte.
Refatoração automática global, dedução de despacho arbitrário e
verificação geral de tipos permanecem fora da cobertura.

A base aprovada é `2b548e74ef31b72ecf3cf9e75e2be99e4becd8d1`.
A configuração do operador está na [especificação](SPEC.md) e não é uma
medição. Nenhuma instalação permanente ou publicação de binários integra
o candidato.

## Aceite por etapa

| Etapa | Estado | Implementação e gabarito | Evidência | Limite |
|---|---|---|---|---|
| 41 | Demonstrada no recorte | PRG editado foi recolhido. Regra Make divergente e ABI incompatível foram recusados. Upgrade e retorno no mesmo prefixo | [Compatibilidade](results/compatibility.json) | Duas revisões oficiais locais comparadas. Só a revisão fixada teve construção validada. Sem migração do protocolo VM |
| 42 | Demonstrada no recorte | CH compartilhado, 188 chamadas paginadas, histórico retido e sentinelas. Escrita de receitas e contexto somente quando há novo snapshot | [Medições](results/storage.json) | Amostras pequenas por projeto. Documentos das gerações ainda se repetem |
| 43 | Demonstrada no recorte | Exportação de pacote local, dois prefixos, colisão, artefato ausente, fixture alterada, troca de pacote e remoção | [Distribuição](results/distribution.json) | Linux x86-64 e toolchain de produção fixada. Hashes de conteúdo não autenticam o produtor |
| 44 | Demonstrada no recorte | Doze perguntas em quatro perfis. Uma consulta medida por pergunta, com preparação e indexação separadas | [Primeira passagem](results/adoption-first.json) · [Repetição](results/adoption.json) | Confirmação de link continua necessária para a candidata pública em hbnf |
| 45 | Demonstrada no recorte local | Instalação limpa, reserva de extras, reabertura, atualização sem mudança, falha induzida, recuperação e regressão herdada | [Candidato](results/candidate.json) · [Regressão](results/regression.json) | A recuperação autorizada substitui a história daquele índice |

## Compatibilidade e cobertura

| Projeto ou perfil | Denominador / resultado | Evidência e alcance |
|---|---|---|
| RTL, hbnf e hbtest em perfis diretos | 1 + 2 + 1 unidades aceitas no exercício de manutenção | Declarações, classe, include, parâmetros, associação estática e candidata externa |
| Aplicação PRG/CH original | 2/2 unidades, 1 recolhida após mudança de CH | Dependência e impacto, chamada gerada pelo PP, recusa de consulta desatualizada |
| Fixture de longevidade | 13/13 unidades, 12 dependentes em cada uma de seis revisões de CH | 188 chamadas paginadas com projeção idêntica; histórico consultável; sentinelas preservadas |
| Reserva `extras/httpsrv` | 1/1 PRG aceito, GetCookie na linha 169 | O primeiro reprodutor parou antes da instalação por seguir o symlink do launcher. Repetição com prefixo correto passou. Sem execução do servidor |
| Core Make e RTL | 112/112 e 74/74 unidades aceitas | 74 reutilizadas na coleta do Core, 38 recolhidas |
| Lote contrib da regressão | 74 descritores selecionados, 15 aceitos, 58 recusados e 1 excluído | Recusas por ambiente e receita continuam visíveis |
| Receitas históricas | 18/18 receitas reexecutadas | Paridade dos produtos e projeção lexical preservada |
| Complementos Cycle 4 | 3 envios instrumentados e 3 rotas HRB | Continuidade de prova nativa, offsets, slots, seleção, entradas, registro HRB e valores de fixtures |
| Plataforma | Linux x86-64, ABI emitido 6, leitor aceita 4–6 | A revisão do compilador, o hash do binário, a versão do produto e o perfil do projeto têm identidades separadas |

Os resultados por família das baterias históricas constam da
[regressão](results/regression.json). Aceite de uma unidade mede coleta
e não mede cobertura de todas as suas construções. Os ensaios de runtime
expõem observações de sessão síncrona. Resultados de link e runtime não
se tornam provas estáticas de outros builds ou execuções.

## Armazenamento e amostragem

O teste mede processos reais da CLI e inclui inicialização Python, I/O,
SQLite e subprocessos. Frio significa primeira indexação em um estado
vazio. Quente significa atualização em estado existente com arquivos
inalterados. O cache do sistema operacional permaneceu habilitado.
Há 34 atualizações quentes, 10 consultas da primeira página,
seis alterações de CH e três atualizações quentes por unidade real.
A amostra fria tem uma medição por carga. As tabelas de cProfile da
atualização quente mostram a inicialização Python e o custo de atualização.
As diferenças de tempo são descritivas e variam com a carga do host.

Na primeira comparação, a base em uso passou de 3.665.920 para
3.211.264 bytes antes da retenção. Após reter dois snapshots, ambas as
execuções ocuparam 1.036.288 bytes. A atualização quente teve p50 de
78,65 para 75,48 ms e p95 de 104,26 para 79,40 ms. O pico de RSS
observado nessa carga foi de 27.724 para 27.608 KiB. A igualdade
canônica das 188 chamadas, o histórico e as verificações SQLite
passaram. O controle inicial de limpeza falhou nas duas sentinelas,
e a repetição preservou ambas. A deduplicação entre gerações,
a retenção física e o tamanho do estado continuam temas distintos.

A primeira passagem de manutenção teve 12 consultas e 14.876 bytes de
resposta, com três divergências de interação. A repetição teve 12
consultas, 15.344 bytes e 12 respostas conferidas com os gabaritos.
A CLI recebeu `impact --header` para uniformizar a consulta por
header. O exercício registrou a chave correta do catálogo de classes
e o uso de `pp-calls` para origem indireta.

## Reprodução e uso

```bash
lab=experiments/upstream-intelligence/41-45-adoption
"$lab/reproduce.sh" compatibility
"$lab/reproduce.sh" storage
"$lab/reproduce.sh" distribution
"$lab/reproduce.sh" adoption
"$lab/reproduce.sh" candidate
"$lab/reproduce.sh" all
```

`all` reúne os sete relatórios herdados em JSON. Os outros comandos
entregam evidências focadas do ciclo. Os reprodutores usam diretórios
privados e versões históricas da ferramenta quando necessário para
as comparações. Os modos nativos exigem os artefatos locais da
toolchain Harbour/Linux. Consulte o [guia de instalação e reversão](../hbci/INSTALL.md),
o [guia por projeto](../hbci/ADOPTION.md) e
as [instruções opcionais para Codex](../hbci/AGENTS-HBCI.md).

## Prontidão e dívida técnica

| Público | Prontidão | Limite ou trabalho futuro |
|---|---|---|
| Manutenção do Core | Piloto assistido em perfis e regras verificados | Ampliar a matriz de revisões admitidas mediante evidência independente |
| Aplicações PRG/CH | Piloto em perfis diretos e receitas revisadas | Cobrir mais opções de receita, caminhos fora do alfabeto atual e versões de host |
| Bibliotecas | Piloto para catálogo, usos e impacto | Distinguir candidato de seleção e exercitar outras receitas de link |
| Investigação dinâmica | Pesquisa controlada | Autorizar fixtures, registrar hashes, versionar o transporte e delimitar isolamento. Concorrência, aplicações arbitrárias e blocos embutidos continuam pesquisa |
| Desenvolvimento assistido por IA | Piloto para localizar, conferir e revisar alterações | Manter gabaritos, conferir fonte e contratos de resposta antes de automatizar consumidores |

| Dívida | Próximo critério verificável |
|---|---|
| Proveniência e dependências dos pacotes | Definir autenticação do manifesto e testar bibliotecas de sistema requeridas em outro host limpo |
| Revisões e plataformas | Construir e verificar paridade em uma segunda revisão oficial e explicitar qual delta admite adaptação |
| Binários nativos preexistentes | Vincular produtos ao build reprodutível e manter a origem indeterminada quando houver apenas hash |
| Retenção física | Separar órfãos atribuíveis de diretórios alheios após corrupção. Planejar inventário de propriedade recuperável |
| Documentos repetidos | Medir deduplicação de proveniência entre gerações e verificar conteúdo histórico e custo de leitura |
| Transporte VM | Versionar os registros autoritativos, validar fluxo incompleto e manter a projeção das fixtures atuais |
| Cliente Harbour | Versionar as respostas JSON consumidas e validar paginação, diagnósticos e argumentos em um cliente de processos |

A direção atribuída a Diego está no
[registro arquitetural](../hbci/HBCI-ARCHITECTURE.md).

## Histórico

- [Base aprovada](https://github.com/diegopego/harbour-core/commit/2b548e74ef31b72ecf3cf9e75e2be99e4becd8d1)
- [41 · Compatibilidade](https://github.com/diegopego/harbour-core/commit/f5377181e2)
- [42 · Desempenho e armazenamento](https://github.com/diegopego/harbour-core/commit/5fd7ddb42c)
- [43 · Distribuição](https://github.com/diegopego/harbour-core/commit/7d2333ef09)
- [44 · Uso de manutenção](https://github.com/diegopego/harbour-core/commit/8a02012bcb)
