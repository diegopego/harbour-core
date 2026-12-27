# Da entrada à ligação
Linhas de [hbmk2.prg](../../README.md) na revisão do mapa. Para reproduzir uma decisão, identifique primeiro o ambiente e o diretório corrente.

1. HB_COMPILER entra nas opções (1505). Se habilitado, hbmk.hbm local injeta parâmetros via HBM_Load sem subprojetos automáticos (2472–2476). Siga HBC_ProcessAuto (2530) e HBC_ProcessOne (10784–10809) para descritores. A lista aDEPTHBC guarda caminho e nível menos um. Compare [exemplos](../../examples/README.md).
2. O plugin pode vir de código compilado por hb_compileFromBuf (9725). PlugIn_Execute_All recebe pre_all (5871), pre_prg (6042), pre_res (6868), pre_c (6986), pre_link ou pre_lib e post_all (7781), conforme ramo. Um traço incompleto pode refletir uma fase dispensada.
3. Em incremental sem limpeza ou reconstrução forçada (6047–6085), cada PRG ou referência @.clp tem saída calculada. Data indisponível, fonte mais novo, FindNewerHeaders habilitado ou checkDepTime podem recolocar a entrada em l_aPRG_TO_DO. Confira também s_getIncludedFiles (8891) e a decisão separada para C (6959). Inferência: só comparar o PRG com o executável perde causas de recompilação.
4. Há chamadas diretas ou em threads a hbmk_hb_compile (6223–6227), que chega a hb_compile (8414–8428). O caminho de buffer passa por hb_compileBuf (8430–8440, 8598). Procurar apenas processos harbour externos pode ocultar trabalho. Para ligação confira cOpt_Link por ferramenta (4228, 5019–5024, 5425), objetos, bibliotecas, flags e saída. Distinga os ramos pre_link (7246, 7354) do arquivamento pre_lib (7453).
5. -traceonly ativa TRACE e DONTEXEC (2910). Há guardas em 6223, 6298 e 7303. A ajuda (16089) expressa intenção. O contexto expõe a flag (10009) e plug_bis a verifica por conta própria. Não há garantia aqui de isolamento de plugins ou ausência de efeitos.

## Consulta e consumidor
Em 2928–2931 e 6120–6153, --hbinfo suprime emissão para nLevel > 1 salvo =nested. Cada emissão escreve JSON mais LF e retorna sucesso antes de conferir todas as dependências. O sufixo permite blocos adicionais, sem converter hbctree em objeto JSON aninhado. A árvore é texto com tabulações por nível, caminhos normalizados e LF. inc é texto yes/no e outputname é condicional. Também saem platform, compiler, cpu, buildname, targetname, targettype, dynprefix e dynsuffix.

[contrib/make.hb](../../../../contrib/README.md) pede a forma simples e decodifica uma vez (492–537). Não extrapolar esse uso para múltiplos blocos. A análise de LTrim está no índice contrib. Revisar saltos de nível e ciclos independentemente. Nenhuma saída foi observada em execução.

## Unidade de trabalho e contexto
Em 2937–2944, -jobs depende de VM multithread e valor positivo. ArraySplit (10230–10255) arredonda o tamanho do grupo, com mínimo um e limite de grupos. Sem pedido positivo encapsula a lista inteira. Em 6200–6229 o comando leva o grupo de PRGs, -n1 para biblioteca ou dinâmica, -n2 no outro ramo, flags opcionais da versão, HB_USER_PRGFLAGS e opções do projeto. A impressão do comando precede a guarda de execução. Em 6993 os C gerados dos PRGs voltam a ser combinados com os C pendentes.

Na ligação (7243–7265), a presença de {SCRIPT} altera as convenções de escape. {FL} combina flags da versão, HB_USER_LDFLAGS e opções locais. {LO} inclui objetos fornecidos pelo usuário e {LS} inclui recursos. Para investigar divergências preserve essas entradas junto do traço. Em 7235–7240 há FErase condicional do alvo no ramo de reconstrução. A condição local não testa DONTEXEC. A alcançabilidade em cada combinação de opções permanece pendente.
