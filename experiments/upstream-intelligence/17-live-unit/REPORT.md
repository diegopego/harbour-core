# Relatório do Upstream 17

O ciclo operacional foi demonstrado com novas execuções do compilador
Harbour. Uma consulta em processo novo seguiu o uso físico de `cPath`
em `dirscan.prg:76:53` à declaração de `HB_DIRSCAN` em `75:22`. A
inversa retornou `76:53` e excluiu o homônimo de `HB_DOSCAN`, declarado
em `51:28`. A unidade reservada `wait.prg` foi incorporada com a mesma
interface. O uso em `56:15` chegou ao parâmetro em `49:18` e a inversa
retornou `56:15` e `56:63`.

A receita real observada foi uma invocação direta para o PRG versionado,
com o diretório `include` do Core. A coleta ocorreu no limite do
subprocesso. A receita registra argumentos, cwd, executável e versão,
regras, defines, busca de includes, modo C, diagnósticos e produtos.
Representar o build oficial completo ainda requer capturar o chamador
de build, suas opções e seus arquivos de configuração. O PRG
real foi compilado por referência no checkout. O ciclo de edição usou
a fixture em área temporária.

## Sessão medida

| Consulta em `edit.prg` | Atualidade | Declaração | Inversa |
| --- | --- | --- | --- |
| Antes, em `10:11` | atual | `LIVEUNIT.XVALUE` em `3:20` | R `8:13`, R `10:11` |
| Após editar o PRG, sem recompilar | desatualizado | abstenção por revisão física | abstenção |
| Após atualizar, em `13:11` | atual | `LIVEUNIT.XVALUE` em `5:20` | R `10:13`, W `12:4`, R `12:26`, R `13:11` |
| Consulta explícita da geração inicial | histórico | `LIVEUNIT.XVALUE` em `3:20` | R `8:13`, R `10:11` |

A edição deslocou a declaração e acrescentou `xValue := CloneValue(
xValue )`. O homônimo de outra função reteve identidade própria. A
criação de `first/branch.ch` preservou os bytes de `second/branch.ch`
e invalidou a geração pela tentativa anterior malsucedida. Após
recompilar, o PP leu o primeiro CH e a inversa perdeu `10:13`. A
edição desse CH restaurou o uso. A unidade independente reteve a sua
geração atual durante as três mudanças.

## Matriz de aceitação

| Controle | Entrada e resultado esperado | Resultado observado |
| --- | --- | --- |
| PRG real e reservado | `dirscan.prg`, `wait.prg`. Resolver declaração e inversa em novos processos e excluir homônimo. | **Passou.** Coordenadas acima. Dois CH observados no PRG principal e um no reservado. |
| Edição de PRG | Deslocar linhas, inserir atribuição e preservar a resposta histórica. | **Passou.** A consulta se absteve antes da atualização e passou de dois para quatro usos observados. |
| Edição de CH | Alternar `HB17_USE` e preservar a unidade independente. | **Passou.** A revalidação apontou a revisão física e a atualização restaurou o uso no ramo ativo. |
| Sombreamento | Criar CH prioritário e manter CH antigo. | **Passou.** A nova existência invalidou e o PP passou a ler `first/branch.ch`. |
| Perfis e emissão | Mesmo PRG em gc0, gc3 e gc3 com `EXTRA`; exigir seleção inequívoca. | **Passou.** Três perfis ativos, abstenção sem seletor, três usos no perfil com define e dois nos demais. |
| Paridade | Executar referência, desligado e ligado com os mesmos argumentos e diretórios. | **Passou.** Status, stdout, stderr e bytes de C/PPO/PPT iguais dentro de cada receita válida. O erro de sintaxe também produziu status, diagnósticos e saídas idênticos. |
| Falhas | Erro de compilação, truncamento, mistura de execuções, ID pendente, origem incompatível e escrita em `/dev/full`. | **Passou.** Nenhuma promoção. A falha de escrita preservou código de saída, diagnósticos e produtos públicos do compilador. |
| Atomicidade | Encerrar depois das gravações e antes do commit; reabrir e recuperar. | **Passou.** Saída 75, `integrity_check=ok`, sem violações de FK e sem fatos da transação interrompida. A nova coleta recuperou o contexto. |
| Concorrência | Intercalar duas unidades e importar uma coleta anterior após a atualização. | **Passou.** Intercalamento determinístico, com rejeição da revisão antiga e de um ticket anterior para a mesma revisão. A unidade independente e os perfis ficaram isolados. |
| Repetição | Reimportar o ticket ativo e repetir a bateria em duas áreas vazias. | **Passou.** Reimportação idempotente, projeções lógicas iguais e inventário do checkout, ignorados e staging idêntico. |

[Asserções e coordenadas](test_live.py) · [Consultas e falhas observadas](results/projection.json)
· [Paridade e medições por rodada](results/evidence.json)

## Medições

Duas rodadas em Linux x86-64. Os tempos são de relógio monotônico.
A coleta mede o subprocesso Harbour. A importação inclui validação
e commit. A consulta de processo novo inclui a inicialização do Python.
O custo de revalidação inclui releitura dos arquivos e hash do executável.

| Operação | Tempo ou tamanho observado |
| --- | --- |
| Build dos dois compiladores | 9,97–10,24 s |
| Coleta e importação de `dirscan.prg` | 1,69–1,73 ms e 7,09–7,26 ms |
| Coleta e importação de `wait.prg` | 1,51–1,93 ms e 7,39–8,48 ms |
| Consulta comum em processo novo | 33,98–37,95 ms, 941 bytes antes da edição e 1.153 bytes depois |
| Revalidação e banco com projeção | 1,02–1,12 ms e 0,47–0,53 ms na consulta detalhada inicial |
| Atualizações após PRG, sombra e CH | 0,98–1,09 ms de coleta e 4,76–6,41 ms de importação |
| Espaço por rodada | 118.784 bytes no SQLite e 115.070 bytes de transporte nas execuções retidas |

O PRG principal persistiu 10 declarações, 23 referências observadas
e três documentos. A unidade reservada persistiu uma declaração, duas
referências e dois documentos. Ao final de cada rodada, o banco tinha
nove gerações válidas, seis ativas, 24 declarações, 50 referências,
18 dependências e 13 tentativas negativas. Os 869 arquivos ignorados
participaram da verificação de preservação. Em paridade, cada receita
foi comparada sem normalizar saídas. O C da fixture consistiu em 1.122
bytes em gc0 e 1.312 bytes em gc3 sem o define adicional.

## Base e limites

A ponta publicada do Upstream 16 no fork era
`be24a73d1b59f364caae4abcf097731d12cb6d20`. A revisão oficial
`4b1fbdf964b8520ccd3a03d710512e50df682f53` é ancestral. As árvores Git
de `src` e `include` são idênticas nas duas revisões e foram conferidas
no checkout antes da construção. O build usou fontes versionados por
referência, com os arquivos do patch materializados individualmente,
e gerou as regras padrão e o cabeçalho de versão em `/tmp`. GCC,
GNU ld, Bison, Python e SQLite foram usados localmente. As tabelas de
análise e os códigos de tokens do Bison coincidiram entre as variantes.
[Revisão oficial](https://github.com/harbour/core/commit/4b1fbdf964b8520ccd3a03d710512e50df682f53)

A configuração declarada por Diego foi GPT-6.2 Sol, esforço Medium,
velocidade Standard e sem subagentes. A sessão trabalhou sem subagentes.
A edição da especificação feita por Diego integra a entrega e sua
cópia em `SPEC.md` é idêntica. A verificação inicial encontrou staging
vazio, ignorados preexistentes e nenhuma instrução `AGENTS.md` aplicável.

O Codex já pode navegar por posição e identidade no recorte
demonstrado e tratar gerações desatualizadas e históricas de forma
explícita. Os obstáculos para ampliar o uso são a cobertura parcial
dos vínculos e a captura da receita real de outros chamadores do
compilador. O observador atual percorre tabelas laterais lineares,
fotografa arquivos completos e revalida todos os documentos da unidade
a cada consulta atual. As medições valem para esta amostra. A janela
entre leitura do filesystem e entrega da resposta está descrita no
contrato.

[Procedimento](README.md) · [Contrato e fronteiras](CONTRACT.md) · [Especificação](SPEC.md)
