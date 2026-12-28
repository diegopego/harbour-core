# src/pp · Lote 01

Biblioteca, programa autônomo e interface Harbour para regras de pré-processamento.

## Quem escreve cada arquivo
No compilador, src/compiler/cmdcheck.c (652–676) trata -p+ ativando fPPT, -p com caminho opcional ativa fPPO e -p- desliga ambos. São flags separadas. src/compiler/hbmain.c (4290–4315) calcula nomes com hb_compPpoFile e encaminha .ppt a hb_pp_traceFile e .ppo a hb_pp_outFile, com falha se a abertura não funcionar. Em ppcore.c confira abertura (5863–5896), texto (5557, 6356) e rastros de substituição e concatenação (4448, 4721). src/compiler/ppcomp.c (409) chama hb_pp_setStdRules diretamente. Compare a escolha dinâmica da ponte da VM. O -w do programa hbpp é outra entrada para .ppo.


Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

## Como rastrear a geração
[hbstdgen.ch](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbstdgen.ch#L47-L49) inclui hbver.h, hbsetup.ch e std.ch. A regra de pptable.c aponta para o executável e invoca a ferramenta do host. Em [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk#L136-L143) há regras de ligação de executável por padrão de nome. Verificar separadamente a regra efetivamente escolhida em compilação cruzada.

### Makefile

Constrói a biblioteca hbpp com ppcore, duas pontes e pptable.c. A regra de pptable.c depende do executável, chama hbpp do host sobre include/hbstdgen.ch com -o e -v e produz também include/hbverbld.h. clean remove o cabeçalho. Ambos os produtos estão ausentes do TSV. Confira a regra auxiliar em config/lib.mk.

[Fonte · 1–42](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/Makefile#L1-L42) · [config/rules.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/rules.mk) · [config/lib.mk](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/config/lib.mk) · [include/hbstdgen.ch](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/include/hbstdgen.ch) · [src/pp/hbpp.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c) · [src/pp/ppcore.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c) · [src/pp/pplib.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib.c) · [src/pp/pplib2.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib2.c)

### hbpp.1

Manual roff da ferramenta autônoma. Documenta -e para nome da função gerada, -u para regras, -w para texto e -o/-v para C e versão. Confira o padrão de -w no código em 789–790.

[Fonte · 1–47](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.1#L1-L47) · [src/pp/hbpp.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c)

### hbpp.c

Programa gerador. Consome linhas via hb_pp_nextLine (264), emite função C com nome padrão hb_pp_setStdRules (214) e aceita extração de versão. Sem arquivo de regras de saída nem de versão ativa fWrite. Em 804–817 troca a extensão para .ppo e delega a hb_pp_outFile. A receita da pasta pede outros produtos.

[Fonte · 1–854](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c#L1-L854) · [src/pp/Makefile](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/Makefile) · [src/pp/ppcore.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c)

### ppcore.c

Motor compartilhado. Investigue hb_pp_tokenMatch e hb_pp_patternMatch (3828–4066) antes de hb_pp_patternReplace (4430), que também escreve o traço (4448–4454). Há caminhos próprios para DEFINE, TRANSLATE e COMMAND (4546–4633). hb_pp_nextLine e hb_pp_parseLine (6092, 6135) permitem consumo sequencial e em memória. Veja abaixo quem escolhe as saídas.

[Fonte · 1–6406](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c#L1-L6406) · [src/compiler/cmdcheck.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/cmdcheck.c) · [src/compiler/hbmain.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/hbmain.c) · [src/compiler/ppcomp.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/compiler/ppcomp.c) · [src/pp/hbpp.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c) · [src/pp/pplib.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib.c)

### pplib.c

Ponte da VM. __PP_INIT guarda o estado sob GC, configura callbacks e caminhos. Sem szStdCh busca __PP_STDRULES dinamicamente (117–124, 177–180), com nome não vazio lê regras externas, com string vazia pula ambos. __PP_ADDRULE exige diretiva e drena linhas respeitando pedidos da VM. __PP_PROCESS entrega texto processado.

[Fonte · 1–278](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib.c#L1-L278) · [src/pp/ppcore.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/ppcore.c) · [src/pp/pplib2.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib2.c)

### pplib2.c

O comentário original nas linhas 3–5 explica a unidade separada para evitar vínculo obrigatório da tabela padrão. __PP_STDRULES (53–58) recupera hb_pp_Param e só com estado válido chama hb_pp_setStdRules. Compare a busca dinâmica em pplib.c e a emissão em hbpp.c. Economia de tamanho desconhecida.

[Fonte · 1–59](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib2.c#L1-L59) · [src/pp/hbpp.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/hbpp.c) · [src/pp/pplib.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/src/pp/pplib.c)

