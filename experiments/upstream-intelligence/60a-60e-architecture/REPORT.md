# HBCI · Ciclo 8B · Arquitetura experimental

A aquisição integrada eliminou uma segunda compilação de fonte no recorte em que B e C entregaram as mesmas ocorrências diretas de A. O protótipo ainda percorre P-code, serializa fatos e paga custo de integração com o build. A continua com cobertura mais ampla. A recomendação para revisão antes do Ciclo 9 é manter A e experimentar uma interface de fatos locais autoritativos, com composição incremental fora do frontend.

Base `37ca197f380ec376ba3cae009e69be593e02efa0`. Diego declarou GPT-6.2 Sol, esforço Medium e velocidade Standard. Sem subagentes.

## Aceite

| Etapa | Estado | Evidência e limite |
|---|---|---|
| 60A | Completo no recorte | A 0.8.0 congelada, referência histórica por SHA e controle negativo. Inventário de produtores, consumidores e perdas. Controle oficial e controle privado desligado exercitados |
| 60B | Parcial | Dois consumidores C, contexto por compilação, produtos C e diagnósticos equivalentes, duas STATIC distintas e Overwrite. Antes da otimização há contagem, e o recorte linear deixa Alert sem prova de chamada |
| 60C | Completo no recorte GNU ELF | hbmk2 real com HBP, HBM, HBC e dois perfis. Verificação de dois slots no mesmo PIE, troca e falta de provedor, mistura recusada e build incremental. Make exercitado em Alert pela receita projetada |
| 60D | Parcial | SQLite entre processos, histórico, falha, versão, cinco comparações limpas, ponto fixo SCC em equações e propagação nos três PRGs. Dependências do CH da fixture são explícitas e operadores sem cobertura encerram a análise local |
| 60E | Parcial | Cinco repetições por variante no recorte comum, com edição e 1, 10 e 100 consultas. Core e cobertura ampla não têm paridade entre as variantes, e os componentes agregados de transporte e análise impedem atribuir toda a diferença a uma causa única |

## Paridade antes da medição

| Pergunta | A 0.8.0 | B | C |
|---|---|---|---|
| Ocorrências diretas em IndependentProfile, Main e MyFunc | Destino, offset e linha emitida mais origem do PP quando disponível | Mesma projeção sobre os eventos | Mesma projeção lida do SQLite |
| Duas chamadas STATIC e literais 10 e 20 | Instâncias próprias verificadas pelo fluxo de valores | Offsets distintos e argumentos separados; ligação STATIC local | Fatos preservados por identidade de função e ocorrência |
| Overwrite | Só a escrita de 20 alcança a leitura | Escrita 15 alcança leitura 20; a escrita anterior está no offset 8 | Mesma relação local disponível entre processos |
| Alert no Core, ramos e fluxo completo até A + 20 | Evidência e fronteiras do grafo cumulativo | Alert para antes da chamada. A análise linear cobre operações dos três PRGs e mantém fronteiras explícitas | Resumo de dependência; sem grafo equivalente a A para essas perguntas |
| Seleção de MyFunc e MyFunc1 | Replays com âncoras separadas no Ciclo 8 | Prova independente dos dois slots no mesmo produto | Mesmo build nativo; composição por provedor local ou candidato único |

A projeção usada nos tempos exclui QOut. Ela valida destino, offset e linha de cada ocorrência. A evidência física de coluna, a cadeia PP, a expansão de contextos e a resolução de link são capacidades adicionais fora dessa comparação. Todas as respostas da projeção couberam em uma página de A. Paginação equivalente sobre conjuntos maiores precisaria de outra carga.

## Autoridade dentro e fora do compilador

O frontend oficial decide posições físicas e expansão, binding, slots, símbolos e emissão. Observar antes de liberar essas estruturas evita reconstruir esses fatos. O cálculo nativo de B ainda interpreta um subconjunto dos efeitos de P-code. A existência de `hb_compPCodeSize()` resolve o tamanho, mas o cálculo de pilha, aridade e retorno continua acoplado à semântica da VM. O limite de 128 entradas e o primeiro opcode sem cobertura são fronteiras do protótipo. O contexto é criado para cada compilação de unidade, reinicializado no lote seguinte e liberado no retorno. O hook final entrega eventos escalares aos dois consumidores e sinaliza falha da aquisição por diagnóstico próprio e ausência de terminador válido. A exportação atual cobre o caminho de geração C. Os alvos em memória de hb_compilebuf() e HRB precisam de eventos e identidade de produto próprios.

O hbmk2 executa `hb_compile()` no seu próprio processo em modo nativo. Na carga de quatro unidades e dois jobs, as duas entradas de trace representam dois lotes que compilam quatro fontes. O texto entre parênteses no trace identifica a receita. O compilador C e o linker são chamados em fases próprias. O registro de antes da otimização inclui frames descartados. Em controls houve 14 observações antes, 13 funções finais e 174 instruções percorridas. Em middle, 2 antes, 1 final e 10 instruções. Em Alert, 4 antes, 4 finais e 357 instruções, com lacuna antes da chamada. [Inventário de autoridade](AUTHORITY.md) · [Eventos nativos](results/native.json)

O nível de projeto deve guardar identidade da unidade, contexto efetivo de build, dependências, seleção comprovada e proveniência. A composição de retorno por SCC trabalha sobre um domínio finito de dependência formal e incógnita. Após uma alteração local, SCCs dependentes só são recalculados quando o resumo de que dependem muda. No ponto da consulta, vale refinar por chamada, reunir a evidência requerida e paginar. A cadeia de 12 chamadas e o diamante passaram também em PRGs compilados. O PRG de recursão mútua com ramo tem dependência desconhecida no recorte nativo, enquanto as equações sintéticas exercitam o ponto fixo com base conhecida. Uma edição de CH com dois consumidores foi verificada em coleta limpa à parte. O protótipo C persiste fatos e equações, mas sua projeção ainda decodifica um payload JSON de snapshot por processo. [Resultados de persistência](results/summaries.json)

A descoberta de timestamp tem implicações para A, B e C. No experimento, hbmk2 tratou uma edição no mesmo segundo como atualização desnecessária, e a retirada de um provedor também deixou um produto marcado como atualizado. O coordenador experimental confere conteúdo de PRG e do CH explicitamente conhecido e força nova ligação quando muda a composição. Generalizar requer dependências emitidas pelo próprio frontend e metadados de receita pelo coordenador.

## Os três PRGs em um produto

| Ocorrência | Slot e relocação no objeto | Provedor verificado no PIE |
|---|---|---|
| Main → MyFunc | `main.o`, P-code 17, linha 3, slot 1, `.data.rel + 0x30` | `middle.o`, símbolo `HB_FUN_MYFUNC` |
| MyFunc → MyFunc1 | `middle.o`, P-code 11, linha 2, slot 1, `.data.rel + 0x30` | `leaf.o`, símbolo `HB_FUN_MYFUNC1` |

O mapa de link situa o objeto e a tabela no produto. A relocação dinâmica do slot aponta ao mesmo endereço que a definição da função dentro da contribuição do objeto provedor. O teste substitui a folha por `alternate.o`, força erro quando ela falta e recusa uma prova de outro perfil. A execução isolada do PIE com exatamente os três PRGs retornou 22. O hash do executável coincide com o recibo dos dois vínculos de link. Os caminhos privados nos JSONs publicados foram abreviados após a verificação local. A fixture isolada do Ciclo 8 observou `22` e, nos checkpoints, `1 2 2 22`. O resumo de MyFunc depende do formal 1 com a folha original e perde essa dependência quando a folha retorna uma constante. [Recibos e vínculos](results/project.json) · [Referência e execução](results/reference.json)

## Custo do fluxo de trabalho

Medianas em ms de cinco sessões por variante, com ordem rotativa, Linux x86-64, Intel Core i7-12700K, 16 CPUs visíveis, GNU toolchain e dois jobs. A rodada definitiva fixou emissão gc0 na referência para comparar com o modo de build da fixture. A receita de aquisição de A ainda acrescenta os flags próprios de observação do HBCI. Frio cria diretórios de build e estado novos e mantém o cache de páginas do SO. O intervalo de separação das edições fica fora da medição. Cada consulta abre um processo. A configuração inicial do perfil de A foi registrada em separado. A tabela vai da solicitação de build à publicação do estado analisado. Reconfigurar o perfil em A entra nos custos de troca de provedor e de perfil.

| Cenário | Controle oficial | Privado desligado | A | B | C |
|---|---:|---:|---:|---:|---:|
| Build e primeira aquisição, perfil configurado | 289,9 | 294,9 | 455,4 | 308,5 | 317,3 |
| Update sem edição | 5,1 | 4,4 | 85,7 | 11,9 | 14,6 |
| Corpo sem mudança de resumo, zero consultas | 245,0 | 247,6 | 347,9 | 263,2 | 259,7 |
| Comentário que desloca linhas | 247,0 | 255,9 | 338,9 | 255,8 | 260,7 |
| CH incluído pela unidade | 245,2 | 254,6 | 337,9 | 267,3 | 257,4 |
| Corpo com propagação de dependência | 246,4 | 256,9 | 336,0 | 261,2 | 259,6 |
| Assinatura | 252,1 | 256,5 | 339,0 | 259,6 | 253,5 |
| Troca da unidade provedora | 252,2 | 256,8 | 401,3 | 264,1 | 256,5 |
| Perfil alternativo e área fria | 293,2 | 304,7 | 485,4 | 310,7 | 302,9 |

O build frio isolado levou 289,5 ms no controle oficial, 294,5 ms no privado desligado, 308,2 ms em A, 300,8 ms em B e 305,3 ms em C. Em A, o índice recolheu quatro unidades na primeira execução e uma após cada edição isolada. B e C compilaram quatro unidades no build frio e uma após cada edição. O update quente recompilou zero em todas as variantes. A primeira resposta fria chegou em 528,6 ms para A, 327,9 ms para B e 336,3 ms para C. No update quente, os tempos até a primeira resposta foram 163,7, 34,2 e 35,1 ms. No ensaio de edição sem consulta, a aquisição integrada já reduziu o tempo do recorte perante A.

| Consultas | Quantidade | A | B | C |
|---|---:|---:|---:|---:|
| Repetidas | 1 | 78,7 | 20,1 | 19,1 |
| Repetidas | 10 | 776,6 | 204,4 | 204,7 |
| Repetidas | 100 | 7.515,9 | 2.050,3 | 1.977,6 |
| Variadas | 1 | 73,6 | 20,2 | 19,8 |
| Variadas | 10 | 745,1 | 197,4 | 189,5 |
| Variadas | 100 | 7.935,5 | 1.920,9 | 1.966,8 |

O build frio consumiu 429,8 ms de CPU no controle, 438,1 com o protótipo desligado, 460,7 em A, 449,1 em B e 453,3 em C. A aquisição fria de A levou 153,8 ms de parede e atingiu pico de 27.852 KiB. Os recibos de B e C levaram 7,3 e 7,4 ms no frio. A persistência de C levou 4,4 ms no frio e 3,0 ms no update sem edição. B e C transferiram 709 bytes de fatos no frio e zero no update sem edição. O estado frio de A ocupou 258.113 bytes, B reteve 709 bytes de fatos, e C reteve 20.480 bytes de SQLite além dos fatos. Esses valores excluem executável, objetos e metadados do coordenador. Nas 100 consultas variadas, os picos por sessão ficaram em mediana em 27.920, 13.752 e 14.184 KiB. A resposta integral de A somou 745.954 bytes ante 2.679 bytes da projeção de B e 2.679 da projeção de C.

C trocou recomposição de dependências por materialização no build e releitura posterior de um snapshot. B e C tiveram tempos próximos na projeção de chamadas. Nenhum dos três tamanhos ensaiados mostrou compensação consistente do custo de C sobre B nessa pergunta. Com cinco sessões, reportamos amostras e medianas. As medições agregadas variam cobertura, formato de saída e estratégia de processamento juntas, e não isolam o custo de cada escolha. [Amostras](results/benchmark.json) · [Medianas](results/medians.json)

A sonda de sistema foi executada fora da matriz e limitada ao frontend para contagem, pois seguir o fork da fase C com strace bloqueou o build. Oficial, privado desligado e B registraram 4 aberturas de PRG e 5 de PRG ou CH, em um processo de hbmk2 com 2 threads criadas. A coleta adicional de A abriu PRGs 20 vezes e PRGs ou CHs 25 vezes, e iniciou 4 processos do compilador observado. Essas aberturas incluem descoberta e checagens de validade. As contagens de execuções bem-sucedidas e PIDs no JSON incluem GNU time e a sonda. Na execução sem tracer, o pico de memória do build completo foi 24.648 KiB no controle, 24.612 KiB no privado desligado e 24.540 KiB em B. A coleta de A transportou 16.088 bytes em quatro unidades. As métricas internas somaram 5,040 ms de coleta, 2,241 ms de decodificação e 17,764 ms de persistência. Elas estão contidas no tempo da aquisição. [Sondas e métricas por unidade](results/resources.json)

O controle do Core coletou 112 de 112 unidades em A. A indexação fria levou 14.047,704 ms, o update quente 184,575 ms, e a consulta de chamadas de Alert encontrou 13 relações. B processou uma unidade de Alert pela receita de Make e mostrou a fronteira. Excluímos uma comparação de velocidade do Core entre arquiteturas por falta de equivalência semântica. [Amostras do Core](results/core-reference.json)

## Regressões e reprodução

O reprodutor histórico validou 18 receitas, Core 112/112, RTL 74/74 elegíveis entre 112 descobertas, m19 62/62, e o lote de 74 descritores contrib. PP, semântica, link, VM, HRB, compatibilidade, adoção, armazenamento e recuperação foram exercitados pelos modos cumulativos. Os modos calls e values revalidaram o cliente Harbour. Values foi repetido após a troca da especificação raiz e validou paginação e histórico. Os casos de precisão mantêm gabaritos separados dos resultados. [Regressões](results/regression.json) · [Gabaritos](WORKLOADS.md) · [Uso por prompt, CLI e cliente](USAGE.md) · [Retomada](PROGRESS.md)

```bash
lab=experiments/upstream-intelligence/60a-60e-architecture
"$lab/reproduce.sh" historical
"$lab/reproduce.sh" native
"$lab/reproduce.sh" project
"$lab/reproduce.sh" summaries
"$lab/reproduce.sh" bench 5
"$lab/reproduce.sh" resources
"$lab/reproduce.sh" resources --trace
"$lab/reproduce.sh" core
"$lab/reproduce.sh" calls
"$lab/reproduce.sh" reference
```

## Recomendação para decisão

Manter o caminho A disponível como referência e mecanismo operacional. Prototipar a emissão opcional de fatos de vinculação e proveniência que só existem no frontend. Manter a composição de projeto, a invalidação semântica e a cache no coordenador externo ao frontend, ativando-as para cargas que se beneficiem. Reter a identificação de cada chamada e a evidência de seleção junto ao build. Fazer consultas de impacto e explicações dependentes da pergunta.

A medição questiona tanto a ideia de que separar aquisição do build sempre facilita a evolução quanto a ideia de que integrar tudo basta para poupar trabalho. A próxima decisão mudaria com metadados autoritativos capazes de cobrir ramos, posições e efeitos com menos duplicação de semântica, paridade em um projeto real amplo e comparação em cache frio, quente e processo persistente. Tipos, contratos, fronteiras confiáveis e efeitos continuam opcionais e explícitos. A API de leitura pode informar um desenho futuro de transformação, condicionado a preservação de identidade, origem e comportamento. [Decisões](DECISIONS.md) · [Dívida](DEBT.md)
