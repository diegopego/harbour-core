# HBCI S1 · Integridade antes de N5

**Resultado parcial.** Corrigida a dispensa por troca do dono observado.
Há integridade verificável da versão ativa sob referência externa e recusa
das corrupções induzidas. Nenhuma regressão nova observada no painel
final. A regressão lexical estrita e duas suítes de catálogo continuam
falhando. Adoção incompleta. Não há aprovação geral nem passagem para N5.

## Proveniência e reprodução

Checkout único, branch experiment/hbci-s1-integrity criado diretamente de
c8f9aa4d727a100aa22bc17f41a1189dee4a44f6. Inicialmente só SPIKE-MAIN.md
modificado, índice limpo. Cópia comparada em /tmp, troca sem conflito.
Primeiro commit d40830526b com os dois blobs idênticos
99e018f7cd955c1de77ff7a10daa90b77c107ecf. Revisão cc9d65c54704631b1088dc7c2d7b62f67f3b445b
cinco commits adiante, somente reviews/post-n4 extraído para diretório
privado. Sem merge ou push. Critérios 0ca81288b6, política 43f28aa0db,
integridade 8c99f4d4f0, contrato 4e512c007e e correção da aplicação do
patch no produto congelado **23ba0b4ca58543d22362114b6e22cac76f73d4b7**.
O primeiro formato de hunk curto foi rejeitado com fuzz zero. Conferidas
as duas inserções após a emissão. O histórico foi mantido. A revisão da
árvore e o recibo de S1.5 vêm depois do produto. Confira os SHAs e a
ausência de alterações com os comandos abaixo.

Na raiz, Linux x86-64 com Core construído, objetos Git locais, Python
3.12.3, GCC 13.3, Bison 3.8.2, patch, hbmk2, unshare e bubblewrap.
Permitir namespaces de usuário e rede. Usar estado novo e prefixo privado.
O reprodutor imprime o diretório em /tmp. Não usa rede ou execução das
aplicações analisadas. Os clientes e controles dinâmicos são fixtures.
Os casos de ABI antiga são históricos. O mapa fica fora da indexação.

```bash
git status --short --branch
git log --oneline c8f9aa4..HEAD
E=experiments/upstream-intelligence
bash "$E/hbci/regression.sh" check
bash "$E/s1-integrity/reproduce.sh" all
git status --short --branch
```

O lançador reúne os ensaios executados por componentes. O sucesso da
campanha exige **reproduzir** as falhas históricas, não as converte em
êxitos. Consulte no temporário parity.log, regression.log, runtime_link.log,
full e summary. Os resultados incluídos aqui são uma execução local,
com tempos, sessões e digests dependentes dos caminhos. Recompor
historicamente a política com os dois arquivos de c8f9aa4 e o respectivo
runtime. Não usar o decisor antigo para consumo atual.

## Aceite e matriz R1–R5

E significa execução própria, I inspeção e R relato não reproduzido.
[Critérios](CRITERIA.md), [antes](before.txt), [depois](results/after.txt),
[inventário e restrições](../hbci/AUTHORITY.md).

|Etapa|Estado no recorte|Prova e limite|
|---|---|---|
|S1.1|Demonstrado|N4 0.13.0, ABI 15, release 21de94dfc48f36b85954794c. Roteiro R1 69 comandos, três pares R2 nos dois níveis e cortes individuais. Primeiro elo abaixo|
|S1.2|Demonstrado|13 controles de política em [gate](results/gate.log), migração histórica com --authority, pares R2 e Mint/Lime. Inventário parcial|
|S1.3|Demonstrado sob confiança local|24 mutações de instalação, dois seletores de TRAY e 11 pares de prévia. Sem resistência a alteração coordenada|
|S1.4|Demonstrado no quadro fixo|Clientes instalados, novo Tide, dois seeds N4, seis cortes nativos, estresse. Sem garantia para todas as transformações|
|S1.5|Parcial|Guarda de árvore e regressão cumulativa. Permanecem três falhas estritas e uma pergunta sem resposta|

|Achado|Evidência, primeiro elo e resultado|Risco residual|
|---|---|---|
|R1 status e diagnóstico|E. stale, unknown e refused com 0. Os 69 códigos coincidiram. Guarda aceitou cinco respostas e recusou oito, além de dois cortes e três adulterações. CLI e cliente destacam E0003 e conservam W0002. ID antigo após update saiu 3|Consumidor que ignora o JSON ainda pode errar. A guarda é para chamada estrutural com argumento|
|R2 F1|E. Doctor testava compiladores. Sem authority.so saía 0 e functions 3. Agora ambos 3. [Instalação](results/installation.log) e [guia](../hbci/INSTALL.md)|A prova independente vem do instalador confiável de fora do prefixo. Doctor sem recibo só é parcial|
|R2 F2|E. Registro artificial sem enter e frame unverified aceito como observed. Perfil diferente e falta de body recusados|Despacho suspenso como prova. Nenhuma certificação de sessão|
|R2 F3 e R5 Mint/Lime|E/I. scope.parent distinguia MINT e LIME mesmo com os mesmos IDs locais. audit.collect perdia esse pai. Antes existing e 0 ou 3. Agora new, no-matching-native-owner-and-site, 1 ou 3. RunR → NewR também new. AB → AC permanece existing/new|Identidade física limitada à cadeia nativa única. Não comprova provedor, execução ou ausência de outras chamadas|
|R2 F4 e F5|E. [Histórico por ABI](results/loop.log), falhas estritas e projeção abaixo|Nenhuma classe ou transferência retirada foi reativada|
|R3 A, B e R5 Indigo|I/R. Trust externo e comparação de candidato não provam produto. E no replay histórico de cinco mudanças de anotação e quatro combinações de rótulo. Não reexecutei Indigo, a matriz de concessões ou setters|Continuam suspensos confiança, promoção de rótulo e contratos. Replay não é coleta|
|R3 C e R5 TRAY|E. provenance trocada no SQLite sem mudar fonte. Antes current explicit NUMERIC nos dois seletores para LOCAL LOGICAL. Agora recusa 3 por divergência. N4 stale na atualização, explícito e ausência em coleta nova, recibo removido recusado|Adulteração induzida, não espontânea. Testemunha separada na mesma base privada|
|R4-1 e R4-2|E. Perda comum após decode preservava decisão ou vínculo redundante. Agora o recibo da projeção recusa ambas. [11 cortes recusados e 11 controles aceitos](results/faults.log)|Não houve prova de edição incorreta espontânea. Prévia não autoriza escrita|
|R5-A|E. Antes faltava motivo por ponta. Sem push conserva argumento, perde formal e explica ambos. Sem receptor conserva assigned, formal e RETURN. Guarda recusa os dois. Cliente e CLI compartilham o mesmo produtor|Descarte e referência sem invocação separados. Nenhum resultado executado inferido|
|R5 seleção e valores|E. [Quatro planos](results/multi.json), 3/4/2/2 unidades, oito consultas externas. Homônimos e troca de biblioteca sem formal inventado. [Chamadas](results/calls.json) e [remoções](results/removal.json)|Pendências independentes de seleção por receita, símbolo, membro e produto e de definições alcançáveis por caminho|

O testemunho de continuidade junta perfil, receita, dependências,
projeto, unidade e cadeia de escopos físicos únicos. A chave agrupa
alternativas. O segundo testemunho compara bytes desde o início nativo
do dono até a chamada direta, ou até o fim da unidade para blocos.
Pode exigir revisão adicional após edições independentes. Ordem,
coordenada ou nome isolado não concedem dispensa. Exceção só se aplica
a um existing com ocorrência owners-v2 e baseline exata. Exceção antiga
fica obsolete-identity e baseline antiga gera revisão. A avaliação não
transforma cobertura parcial em certificação.

## Instalação e ciclo de vida

0.14.0, ABI 15, release 252c4018a6115d2aca807e05 e distribuição
53af9c968025bc98305d4228, 52 arquivos por versão ativa. SHA-256 de
authority.so cbe4dce430c9b41e777c3c0923016d8a4ff2c0b41def885c4243b7b9802bc488.
[Hashes de ambos os compiladores e ferramentas](results/cost.json).
Recibo externo gerado antes da publicação. Foram retirados e trocados
consumidor Python, PRG, biblioteca, compilador, manifesto e lançador.
Reversão ABI 14 → S1 → ABI 14 restaurou consulta e release. A prova se
limita aos bytes ativos no momento da leitura. Uma referência nova requer
nova construção. A ABI do transporte não mudou.

Em src/compiler/hbcomp.c, Clear e Free convergem em Dealloc. Free
despacha DELETE antes disso. Em include/hbexprb.c, ArgList percorre
os filhos reais. A redução pode substituir pParms, a extração de array
copia para novo corpo e a transformação i18n pode limpar o corpo copiado.
A busca anterior de hbci_push aceitava o primeiro ponteiro igual.
A associação expira ao voltar de HB_EXPR_USE e na desalocação, e dois
donos não permitem escolher um. [Estresse](results/lifetime.log) em
48 grupos com aninhamento, vizinhança, Chr, extração de array e IIf.
240 emissões, 221 reutilizações após desalocação, 288 posições confrontadas
no subgrupo aninhado, transporte e produtos idênticos com e sem registro
temporário de endereços. Não demonstrada associação falsa espontânea em
N4. A cópia i18n foi inspecionada, sem ensaio específico. A sonda privada
vale apenas para este teste. [Caso novo](results/extra.log) e seed 869332107
após congelamento, além do seed 913702461. Não houve sessão independente.

## Regressão e custos

[Controles detalhados](results/checks.json). N1 8/8 em cada nível 1 e 3,
HBP, conflito, cliente, remoção e paridade inclusive entrada inválida.
N2B 21 recusas, N2C 12 atuais e duas na ABI 12. N3 descarte recusado,
17 casos de expressão e controles de remoção. N4 preservou savebuff
6/18, adir 18/83, readkey 1/15 e alert 16/94 em alvos/intervalos.
41/41 e 210/210, conferidos com native-expressions/results/audit.jsonl
inclusive hashes de fonte, candidata e diff. Somente streams variam.
A aplicação de prova ocorre em cópia temporária de um PRG por vez.

|Universo|Resultado literal|
|---|---|
|Operacional e runtime_link|Falhas em test_operational.py:193 e runtime_link.py:139 por catálogo. Os ensaios posteriores isolados não anulam essas falhas|
|Escala na continuação isolada|M19 62/62, RTL 74/74, Core 112/112, cinco mutações de traço recusadas|
|PP e contrib|74 descritores, 301 descobertos, 226/226 elegíveis, 75 excluídos pela receita|
|Adoção|11/12, pendente GetReadVar|
|Lexical estrita|Falha na primeira receita real-gc0. Diferencial separado em 18 receitas por instalação, 16 válidas e duas inválidas, paridade de produtos e diagnósticos oficial/desligado/ligado|

[Diferenças completas por ABI, inclusive alvos](results/abis.json).
Na projeção contra Marco 20, ABI 9, 10 e 11 iguais nas 16 válidas.
12 e 13 acrescentam A em dirscan 57:13, 91:16 e 121:16 e menuto 305:13.
14 e ambas as 15 acrescentam também U → A em menuto 310:17.
14/16 iguais nesses cinco últimos ensaios. Nenhuma diferença S1 × N4.
Não foi descontada a falha original.

Custo observacional, três passagens sequenciais em 25 alvos por versão,
75 amostras por versão. Medianas S1 em ms de referência 1,174, desligado
1,100, ligado 1,464 e prévia interna 69,855. Fluxo mediano 58.080 bytes.
N3 1,199, 1,124, 1,424 e 65,489, fluxo 50.271 bytes. Máquina sem controle
de carga, inclusive concorrência de outras suítes. Nenhuma meta inferida.

Incidentes de execução. O sandbox impediu NETLINK_ROUTE. A repetição
usou namespaces sem rede. Uma primeira execução de N1 coincidiu com a
remoção temporária do compilador e N2C com a de authority.so, confirmadas
nos diagnósticos. Repetidas sem a interferência. O reprodutor serializa
as mutações. O diferencial exigiu o diretório privado hb-up19 do executor.
Um ensaio de irmãos revelou colisão de variável local com o cronômetro,
corrigida antes do congelamento. A ativação futura depende de decisão
separada. Preservar os bloqueios do plano.
