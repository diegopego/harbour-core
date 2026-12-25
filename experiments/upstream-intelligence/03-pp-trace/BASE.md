# Base e proveniência

O operador declarou GPT-6.2 Sol, esforço Medium e velocidade Standard.
O experimento foi executado sem subagentes.

O experimento parte de `experiment/upstream-02-pp-origin` em
`94a3b33fa8b83a49e68256604414391f6b1a92fc`. O controle de fonte é o Harbour
oficial em `4b1fbdf964b8520ccd3a03d710512e50df682f53`. `git diff` confirmou
igualdade de `src`, `include` e `config` rastreados. O blob de
`src/pp/ppcore.c` é `5b1f289969edac54abda5c79405cea4c806b25e7`
no checkout e no controle. A revisão mais recente que tocou o arquivo
no histórico da base é `7841ca5bb1b8f59021c386a2207f2aea48a551b6`.
[ppcore.c oficial](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c)

A sonda pública é o `probe.c` de Upstream 02, usado diretamente do
checkout. Na ligação principal, `official.o` vem do fonte oficial.
Em B, `copy.o`, `output.o` ou `physical.o` vem do mesmo fonte com os
patches incrementais. O mapa e `--trace-symbol=hb_pp_tokenGet` confirmam
cada provedor e detectam a extração indevida de `ppcore.o` da biblioteca.
O controle `archive` resolve o símbolo em `libhbpp.a(ppcore.o)`. Todos
reutilizam a tabela embutida e dependências das bibliotecas existentes.
[Registro dos provedores e SHA-256](results/observations.json)

O Harbour e o hbmk2 locais declaram 3.2.1dev, revisão de 11/12/2026,
anterior ao controle de 24/12/2026. `harbour -build` declara GCC 13.3,
Clipper 5.3b e Clipper 5.x undoc. O cabeçalho gerado `hbverbld.h` carrega
a mesma revisão local. Os hashes identificam os artefatos reutilizados
e os arquivos disponíveis no diretório de bibliotecas do hbmk2. A data
de revisão e o cabeçalho gerado não atestam todo o conjunto de fontes,
flags de C ou opções desses arquivos estáticos. A compatibilidade foi
aferida no conjunto de entradas publicado. O C emitido e a execução
usam as ferramentas locais na configuração padrão Harbour, com
`-gc3 -q0 -n -p -p+` para a coleta do compilador e `-gtstd` para
o executável nativo. Nenhuma variante instrumentada foi ligada ao
compilador ou à VM.
[Identificação das ferramentas](results/observations.json)

O GDB estava disponível. O objeto local e o compilador não exibiram
seções de depuração e `info line hb_pp_matchResultAdd` não resolveu a
linha no binário. Para B, a alternativa foi compilar somente o núcleo
do PP e a sonda com GCC 13.3.0, `-O2 -g0` e as mesmas opções de
diagnóstico nos quatro núcleos. O modo físico foi aferido em Linux com
arquivos regulares. Usa-se `ftell` antes da leitura da linha, no mesmo
fluxo de arquivo do lexer nativo.
