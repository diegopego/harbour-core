# N5 · A referência de implementação de GetReadVar

**Entrega parcial.** A consulta instalada chega do ponto 89:11 de
[src/rtl/tgetlist.prg](../../../src/rtl/tgetlist.prg#L89) à referência
de função do envio a oClass e ao alvo estático local
**HBGETLIST_GETREADVAR**, com origem no método da linha 755.
A escrita do método na classe depende da execução do construtor.
Não foi executada uma aplicação do Core. O catálogo continua retirado.

## Onde ocorre cada decisão

1. **Declaração.** O PRG inicia HBGetList em 71. Na expansão do PP,
   [hbclass.ch](../../../include/hbclass.ch#L281) emite _HB_MEMBER e o
   envio. A produção DecMethod em harbour.y:1262 consulta hb_compMethodAdd.
   hbmain.c:1136 retorna NULL abaixo de 3. Com -w3 a declaração observada
   é HBGETLIST, GETREADVAR. Em -w1 não existe esse testemunho. Não unir
   os perfis. A linha 750 usa GetReadVar como argumento de ReadVar.
2. **Intenção e referência.** No PPO, a construção da linha 89 contém
   `oClass:AddMethod( "GetReadVar", @HBGetList_GetReadVar(), … )`.
   O proprietário observado é HBGETLIST. O receptor é uma expressão
   vinculada a OCLASS. A posição 2 é uma tomada de referência, selecionada
   como F nos dois perfis. O símbolo local e a tabela indicam a mesma
   função estática. A cadeia direta inclui 755:1. O conjunto mais amplo de entradas do padrão inclui 755:8. A linha 756 chama
   hb_GetReadVar sobre ::oGet. Esse auxiliar é outro símbolo.
   A API mostra a estrutura. A interpretação da intenção acima vem da
   inspeção da regra e da implementação conhecida de HBClass. Um objeto
   arbitrário pode oferecer seu próprio AddMethod.
3. **Preparação e instalação condicional.** hbclass.ch:241 protege a criação
   com o estático e __clsLockDef. O PPO mostra o caminho por HBClass():new.
   Em [tclass.prg](../../../src/rtl/tclass.prg#L85), HBClass associa Create
   e AddMethod aos auxiliares locais nas linhas 85 e 91. AddMethod:385
   acrescenta seletor, símbolo e escopo a aMethods. ENDCLASS na 141
   expande Create e liberação em ALWAYS (hbclass.ch:248–251). Create:195
   obtém o handle em 213 e percorre aMethods em 238–241. Usa os campos
   de hboo.ch:112–114 para chamar __clsAddMsg com HB_OO_MSG_METHOD.
4. **Tabela na VM.** Em [classes.c](../../../src/vm/classes.c#L3300),
   __CLSADDMSG valida handle e nome, pode desviar para outra espécie de
   mensagem e chama hb_clsAddMsg em 3352. A função começa em 2876.
   Pode recusar classe bloqueada em 2891. Para método usa hb_objGetFuncSym
   (2595 e 2973), aceita o símbolo ou faz busca dinâmica no caso string.
   Argumento inválido pode gerar erro 3000. Após hb_clsAllocMsg há
   tratamento do slot anterior. A recusa de hb_clsCanClearMethod está
   sob #if 0 neste Core. A escrita de pMessage e uiSprClass precede
   **pNewMeth->pFuncSym = pFuncSym** em 3080. SYNC ainda pode mover o
   símbolo para pRealSym e instalar o wrapper. Essa descrição localiza
   a decisão. A consulta estática não viu o handle ou essa alteração.
5. **Despacho.** Não há prova do destino em execução do envio da 750.
   Nenhum número de chamadas, corpo no ELF ou linha de declaração
   certifica o receptor, a tabela corrente ou o frame executado.

## Aceite e falsificação

|Etapa|Evidência executada|Limite|
|---|---|---|
|N5.1|[Base](before.txt) e [critérios](CRITERIA.md) anteriores ao produto. Reproduzidos 193, 139, 11/12 e 80I.|S2 já tinha F e pFunc. Faltava a aresta do envio.|
|N5.2|[Decisões](DECISIONS.md), Clang, GNU ld, nm, GDB, observe-link.|Laboratório Linux x86-64 ST. Sem integração obrigatória dessas ferramentas na consulta.|
|N5.3|[CLI e cliente](../hbci/REGISTRATION.md), 6/6 consultas Core, dois perfis, busca por posição e ID. Settle 82 → 656, Reader 83 → 234, GetReadVar 89 → 755.|A declaração é outro resultado por origem. Nenhuma atribuição de classe pelo nome do proprietário.|
|N5.4|8/8 referências no controle com variação de PP e avisos, 8/8 nos dois novos PRGs antes e depois da troca de CH, oito cortes e controles de integridade.|Fontes geradas depois do congelamento, no mesmo operador. Não houve sessão independente de descoberta.|
|N5.5|Campanha discriminada abaixo. Três falhas históricas mantidas.|Adoção 11/12. Não há aprovação geral.|

[challenge.py](challenge.py) escreve delta e ridge em área privada.
Fern e Willow usam Tilt, Linen e Amber usam Glide, com herança e
redefinição. Trocar apenas o header inverte as duas referências mantendo
seletores e contagens. O resultado anterior fica stale e o ID antigo
é recusado após update. A declaração Phantom.Echo não cria classe.
Pack contém duas referências distintas. Consultar Pick alcança também
Wrap pelo argumento e exige resultado ambíguo. O mesmo fenômeno ocorre
com 750:17. Um homônimo avulso não produz envio. Em negative.py um
AddMethod com receptor desconhecido mantém o vínculo local de LocalSky
sem instalação. MissingSky não tem fornecedor local. A referência
isolada do retorno fica fora desta consulta.

Os oito mutantes são exports parciais em /tmp e suprimem o produtor
antes dos contadores. Sem member, o envio permanece. Sem send, a
declaração permanece. Sem matched-input, a consulta ao texto de Mark
perde o envio mas a do disparo de MESSAGE mantém a referência. Sem
literal ou receptor só a ponta correspondente desaparece. Retirar
a identidade do filho, a seleção F ou o provedor local interrompe a
cadeia respectivamente em reference-expression, reference-selection
e local-provider. Para o último corte são retiradas juntas as duas
projeções do mesmo pFunc, pois divergência entre elas invalida a coleta.
O tipo de argumento continua observável.

Estados e IDs separados por perfil. Rejeitadas trocas de coleta,
expression_origins e origin_graph nas duas gerações alteradas e JSON
truncado. A parte relations idêntica byte a byte não constitui teste
de troca. A paridade confronta referência oficial recompilada, overlay
desligado e ligado em quatro combinações com diagnósticos e produtos
iguais. 22 recusas de fluxo incluem truncamento, ABI 15 e perda de
eventos com novo checksum externo. A cobertura usa contagens e
identidades vivas. Integridade local não autentica um produtor ou uma
reescrita coordenada dos fatos, recibos e selos.

## Ferramentas e execução sintética

Inspecionados 01-tools, 15-harbour-c, 80D, 80I, inventário 80A–E,
S2 e parecer da revisão cc9d65c54704631b1088dc7c2d7b62f67f3b445b via
git show. clangd e Serena ficaram na investigação histórica. Clang
18.1.3 inspecionou a mesma unidade agregadora hvmall.c usada para
a VM privada GCC 13.3 -O0 -g -Iinclude. O AST do wrapper mostrou
três referências a hb_clsAddMsg. GNU ld 2.42 com --trace-symbol e mapa
apontou libhbrtl.a(tclass.o) como um dos consumidores e libhbvm.a(hvmall.o)
como fornecedor no link normal. Nos controles de depuração o fornecedor
é o objeto privado. GDB 15.1 parou em classes.c:3081 e na entrada do
corpo da fixture. O custo adicional inclui compilação com DWARF, link
e processo por ensaio. Não extrapolar para MT ou outras flags.

* Sem criação de Pebble, nenhum evento de Mark nessa classe. Com
  create, escrita de Ochre sem entrada. Com run, escrita, entrada
  e saída O. Repetindo com -dFLIP, Indigo e I. Mist não foi criada.
* Em locked.prg a VM instalou Light e depois Dark. A chamada seguinte
  pediu Light após __clsLock. A VM tomou a recusa em 2892, entrou
  em Dark e imprimiu D. A última chamada não identifica a implementação.
* session_controls.py confere as seis transcrições de Pebble do ensaio
  contra sequência, modo, saída, finalização e hash do ELF local.
  16 contraprovas incluem troca de produto, truncamento, remoção da
  entrada e inversão da ordem. São oráculos para esses casos confiados.
  Não existe importação de sessão nem garantia de autenticidade.

Na compilação separada do Core, [link.py](link.py) reusa observe-link
e bridge.generated. Confronta snapshot, geração, produto C e slot
pelo ID do símbolo selecionado. A entrada da tabela de GetReadVar
referencia a função local, com relocação R_X86_64_64 em 496 para
.text + 7472 no objeto desta receita. A oferta local aparece também
no ELF ligado com driver mínimo, jamais executado. As 47 seleções
do relatório de link não são 47 registros. O laboratório consulta
o registro interno de build para o controle, fora do cliente instalado.

## Reprodução e procedência

Base f301eedfa1e9a96dac0bcee823cdf9fb0da31b04. Somente SPIKE-MAIN.md
substituído, índice limpo, branch novo sem referência remota inicial.
Mandato da9a743d64, critérios 35230953ec, recibo 8920169ccf, alternativas
36d065dce9. Produto **5bb001989cd4765b9a3399f57353eee9d001083e**,
recibo eba570dc5f, desafios d3a4ea8b9e, campanha em 95e7eaf754.
Versão 0.16.0, ABI 16, release 1cb07a3dc200562c58752a4b, 54 arquivos
ativos. O SHA do produto fixa o instalador e o runtime. Conferir
externamente esses bytes e a revisão de autoridade antes da execução.

Na raiz limpa usar Linux x86-64, Core construído, Git com os objetos
históricos, Python 3.12, GCC, Clang, binutils, GDB com ptrace local,
Make, Bison, patch, hbmk2, bubblewrap e unshare com namespaces de
usuário e rede. Não alterar HEAD nem insumos durante a campanha.

```bash
E=experiments/upstream-intelligence
N=$E/native-registration
git status -sb
git diff --exit-code 5bb001989cd4765b9a3399f57353eee9d001083e -- "$E/hbci/install.py" "$E/hbci/hbci_runtime"
bash "$E/hbci/regression.sh" check
bash "$E/hbci/regression.sh" all
# Equivalente para a campanha completa
# bash "$N/reproduce.sh" all
```

O lançador imprime o caminho privado D. Ver logs individuais, summary e
full. Duas verificações adicionais, sobre a mesma execução, na raiz

```bash
python3 -B "$N/session_controls.py" "$D"
HOME="$D" TMPDIR="$D" unshare -Urn bash "$N/s2guard.sh" "$D/s2guard" "$D"
```

As provas compactas em [results](results/) guardam a projeção da
consulta, hashes, cortes e resultados. Os IDs, caminhos privados,
ELFs com debug e tempos podem mudar entre processos e builds.
[Prompt neutro](PROMPT.md). Para reverter usar prefixo e estado
separados do produto S2. A ABI 16 recusa fluxo 15. A guarda atual de
call-relations/2 aceita respostas válidas dos dois produtores.
A prova s2guard usa a base original sem modificar o ensaio de S2.
No executor temporário N5 o teste de ABI futura altera 16 para 17.
Manter 16 faria a mutação coincidir com o controle positivo. A troca
do transporte em N1 e o isolamento da árvore histórica de 80E ocorrem
em cópias dos lançadores, sem reescrever locks nem asserções de catálogo.

### Incidentes

* A primeira tentativa de ptrace foi recusada pelo sandbox. A sonda
  foi repetida com permissão e namespace de rede privado.
* Durante desenvolvimento, a consulta pelo módulo fora do prefixo
  retornou stale por ausência do manifesto. O ensaio de integração
  usou montagem temporária para a CLI, seguido da instalação congelada.
* O teste de 750 supunha um envio. Há dois, pai e filho. A posição
  6:14 de Fern alcançou só NEW. O teste de ambiguidade passou a exigir
  os dois envios em uma expressão aninhada e conservou a negativa
  homônima. O primeiro corte de seleção tinha âncora repetida, recusada
  antes do build. A âncora passou a identificar só up18_selected.
  Na checagem de link foi preciso resolver caller.o pelo cwd do build.
* Uma passagem preliminar por componentes encontrou KeyError em
  preprocessor.py:318 ao ler counts de hbtip. O commit dos desafios
  coincidiu com a execução. project_run tinha contexto vazio entre
  hbtinymt em eba570dc5f e hbtpathy em d3a4ea8b9e. HEAD participa da
  validação antes da publicação. A causa é compatível com essa troca,
  sem diagnóstico original conclusivo. Update isolado reaproveitou
  18/18. A campanha integral seguinte usa estado novo e HEAD estável.

## Regressões e limites

* Controle da árvore com 47 arquivos do runtime e 17 regras históricas.
  Onze desvios recusados. Política com 13 casos de gate e 15 de owners,
  inclusive revisão conservadora por mudança posterior. TRAY recusado
  por posição e ID. Instalação direta e distribuição com manifesto
  repetível, 24 mutações recusadas. Guarda com 7 positivos e 40
  negativos. A guarda nova leu 7/7 páginas genuínas da ABI 15.
  2143 omissões recusadas com checksum original, 1089 aceitas ao
  recalcular. Troca coordenada de formais e slots aceita com novo
  checksum, como em S2.
* N1 com 8/8 por perfil. N2B com 21 recusas e N2C com 12 atuais e
  duas históricas. N3 preserva 41 alvos e 210 intervalos, savebuff
  6/18, adir 18/83, readkey 1/15, alert 16/94. N4 local e cortes,
  quatro planos de 3/4/2/2 unidades. Sem escolha entre unidades.
  Testemunhas de vida com 240 listas e 218 reutilizações. Transformação
  i18n e três filhos confirmados. ExitKey em browse.prg:356:15 mantém
  quatro retornos, 377, 379, 382 e 385.
* **Recuperação de TabCount.** O argumento de Goto em teditor.prg:444
  contém uma soma. Ao receber a lista de ObjectMethod o observador
  reutiliza hbci_operands sobre cada argumento. A ligação ao filho
  direito em 444:32 passou de consumer-expression ausente a right,
  com guarda 0. Em 482:45 continuou argument. Mesmo provedor 757 e
  retorno 758. O elo observado é sintático. Nenhuma conclusão sobre
  a avaliação de Goto ou a origem do valor.
* **Falhas estritas.** test_operational.py:193, AssertionError, classes
  zero e authority.class_registration. runtime_link.py:139,
  StopIteration, RESULT sem candidatos nem próxima página.
  cumulative.py:67, AssertionError em real-gc0, primeira diferença
  AFILE 57:13. O diferencial separado preserva as três adições A em
  dirscan e uma adição e uma troca U → A em menuto. As cinco têm
  testemunho VARREF. Não se alteraram as asserções.
* **Continuação isolada.** M19 62, RTL 74, Core 112, cinco mutações
  de traço recusadas. Em 74 descritores contrib, 301 descobertas,
  75 excluídas e 226 elegíveis aceitas, hbtip 18/18. A pergunta
  histórica exige uma linha de classes com HBGetList e implementação
  755. A nova consulta não cumpre esse contrato. Mantidas 11 de 12.

[Custos](results/cost.json) em 25 alvos, três rodadas por ABI. Medianas
da ABI 16 em ms, oficial 3,355, desligado 3,191, ligado 4,429,
prévia 160,402. Stream mediano 58.404 bytes. Na ABI 14 a prévia ficou
em 149,517 ms e o stream em 50.271 bytes. Em tgetlist o fluxo ligado
chegou a 2.132.896 bytes em -w1 e 2.082.341 em -w3. Consulta detalhada
por ID com CLI em processo novo, uma amostra por perfil, 245,27 e
228,80 ms respectivamente. Carga concorrente. Não há meta ou alegação
de melhoria. O reprodutor também verifica a reversão à ABI 14.

**Decisão.** Manter a consulta de navegação por estrutura em prefixo
privado sob confiança no produtor e no índice. Um intervalo no PP
pode cobrir vários nós, a posição física simples pode ser nula e a
lista de argumentos pode ser parcial. Faltam identidade da classe
efetiva, caminho até a alteração da tabela, seleção geral de produto e
observação do despacho. Não liberar edição, inferência, fluxo, N6
ou 91–95. A descoberta por outro operador permanece pendente.
