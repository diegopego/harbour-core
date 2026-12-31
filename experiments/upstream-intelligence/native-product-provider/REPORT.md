# N6 · Quem forneceu MyFunc1?

Em pair.prg, linha 7, as chamadas das colunas 11 e 26 recebem a
definição de **libchoice1.a(leaf.o)** na primeira construção. Trocando
só choice.hbc, recebem **libchoice2.a(leaf.o)**. A posição, o símbolo
HB_FUN_MYFUNC1, o nome do membro e até o endereço final 58160 coincidem.
Os bytes dos membros e a contribuição registrada por GNU ld mudam.
A seleção é do link indicado. Uma chamada Harbour pode depender depois
do registro e da resolução da VM.

[Guia instalado](../hbci/PRODUCT-PROVIDER.md) · [Pergunta neutra](PROMPT.md) ·
[Dados](results.jsonl) · [Critérios anteriores](CRITERIA.md) ·
[Alternativas](DECISIONS.md)

## Cinco etapas

|Etapa|Resultado no recorte|Fronteira|
|---|---|---|
|N6.1|Instalação N5, Bruma.Tecer antes dos gabaritos, quatro planos N4 e corpus congelado em a4fdb3ede2|Mesmo operador, sem descoberta independente por outro usuário|
|N6.2|Da ocorrência física ao ELF do hbmk2 com prova de contribuição e definição|Linux x86-64, GCC, GNU ld, símbolos fortes em .text|
|N6.3|CLI e cliente por posição e ID nas 12 consultas positivas do painel, instalação nova|Build explícito, uma unidade consumidora por construção|
|N6.4|Dois projetos inéditos, quatro escolhas, 20 cortes e 20 restaurações, controle fraco e importação dinâmica|Integridade sob confiança no produtor, checkout, arquivos e índice|
|N6.5|Duas chamadas reais em dois PRGs da RTL e campanha cumulativa|Aplicações não executadas. Três falhas herdadas e adoção parcial|

## Leitura das provas

* O caso de três unidades permanece o de native-call-relations/multi.py.
  Main 3:15 → middle.o, MyFunc 2:15 → leaf.o. Duas construções
  distintas com o mesmo hash do ELF. Não compor formal, retorno ou
  dependência entre elas. O plano com quatro PRGs e conflito permanece
  só como controle de candidatos.
* Em pair, 4/4 respostas. O compilador conservou expressões diferentes
  e selecionou o mesmo símbolo na mesma geração. O slot 1 aponta para
  uma única relocação R_X86_64_64 no byte 48 da tabela. Não há uma
  relocação por chamada. Nas duas ordens, F em 6:18 não invoca e a
  declaração Distant em 2:16 não produz uma chamada. O .hbc obsoleto
  retira a página e update impede reutilizar build e ID anteriores.
* Após o SHA, seixo/Orvalho 4:11 e lagoa/Casulo 7:11 permutaram sul e
  norte com rio.o em ambos. Cada uma das quatro escolhas foi conferida
  com o mapa de referências cruzadas de uma construção independente,
  nm no ELF indicado, objdump no consumidor e ar no archive. Uma nova
  ligação é só controle de repetibilidade. A prova vem do mapa, trace
  e ELF da própria construção. Cliente e CLI consomem o mesmo produtor.
* Em cada projeto novo, troca do mapa por outro build, alteração de
  bytes no archive, ELF, trace e HBP e remoção do objeto consumidor e
  da cópia extraída do membro produziram stale. Retirar geração, slots
  ou comandos do recibo SQLite sem alterar o ID causou recusa. Restaurar
  cada entrada recuperou a página original. Os testes de integridade
  não simulam falsificação coordenada de produtor e referência.
* Em extra.sh o linker extraiu other.o para Cable e usou strong.o para
  Atlas embora other.o oferecesse Atlas fraco. Em dynamic.sh, liblagoon.so
  consta em NEEDED, HB_FUN_CORAL é U em nm -D. Consulta unknown. Em
  twins.sh a mesma biblioteca sob dois nomes gerou ELF idêntico,
  SHA-256 b8142cd5a6d6251065f0a5be519d3c00af8a92f4957b3ea52a146fdaca73c934.
  Os recibos identificaram libleft.a e libright.a separadamente.
* Universo Core tentado de exatamente 2. Cópias verificadas byte por
  byte de src/rtl/alert.prg 57:21 e src/rtl/adir.prg 70:4 num HBP
  privado com driver vazio. HB_FUN_HB_COLORINDEX → libhbrtl.a(colorind.o)
  pelo byte 176. HB_FUN_HB_FNAMESPLIT → libhbrtl.a(fnsplit.o) pelo 80.
  Nada sobre outro produto Make, caminho físico do corpo ou execução.

## Custo e reprodução

Dez builds distintos com medição no painel, 573,0–950,3 ms, mediana
657,3. Doze processos de consulta por posição, 119,7–154,8 ms, mediana
127,6. JSON reserializado de 5501 a 16517 bytes. Estado de pair com
duas construções, 4,1 MiB. Carga concorrente. Amostras brutas em
results.jsonl, build_ms repetido quando o ID se repete. Sem meta de
desempenho. As coletas retêm mapas, objetos e produtos privados.

Base 1ebe3f2592262314299e23a47d98fb4572b69ceb. Produto congelado
**062f4469a0391898e813682958157cefd865b0a7**, HBCI 0.16.1,
release local 67000ed58cd60fc3bfc357b6. Na raiz limpa, Core construído,
Git com histórico completo e pré-requisitos de N5, inclusive bwrap,
unshare, GDB e ptrace para as fixtures sintéticas. Não mudar HEAD
ou arquivos durante a campanha. Conferir verificador e referência
externa antes de executar.

```bash
E=experiments/upstream-intelligence
L=$E/native-product-provider
git diff --exit-code "$(cat "$L/PRODUCT")" -- "$E/hbci/install.py" "$E/hbci/hbci_runtime"
bash "$E/hbci/regression.sh" check
bash "$E/hbci/regression.sh" all
# Entrada equivalente para a campanha
# bash "$L/reproduce.sh" all
# Apenas a instalação e casos N6
# bash "$L/reproduce.sh" new
```

O lançador imprime D, em /tmp. Consulte results.jsonl, campaign.log,
summary e full. IDs, tempos, caminhos e hashes podem variar. Somente
fixtures sintéticas revistas, ferramentas e clientes podem executar.
A montagem histórica oculta os laboratórios posteriores para o
congelamento antigo. A fiscalização atual verifica a árvore inteira
fora dessa montagem.

Como controle adicional, bytes.py extrai com objcopy a seção .rodata
inteira de cada membro nos três pares discriminantes e dos executáveis.
Nos seis hashes de produto desses pares, exatamente um dos dois blocos
aparece uma única vez, o esperado em cada ordem. Os blocos têm 12 ou 13
bytes. Não houve interpretação de P-code. Coincidências, otimização e
dados compartilhados impedem generalizar esse oráculo. Ele fica fora
da consulta.

## Incidentes e regressões

A primeira campanha em 6549109ada adaptou o lançador N5 em /tmp.
Sua procura inicial de Git relativa ao script emitiu um diagnóstico
porque o diretório temporário não é checkout. A execução continuou
na raiz correta, conferiu o diff e as duas SPEC históricas e executou
as guardas. Eliminada a segunda mudança de diretório na cópia gerada.
Os controles dynamic, twins e bytes foram executados separadamente
sobre a instalação e evidências dessa campanha e incluídos no lançador.
O exemplo do guia foi executado em outro prefixo limpo.

* N5 em -w1 e -w3, 6/6 no Core, Settle, Reader e GetReadVar até 656,
  234 e 755. Declarações somente em -w3. A relocação local do último
  permanece no byte 496. Oito cortes, paridade com 22 rejeições e
  sessões sintéticas de instalação, entrada e bloqueio. A pergunta
  histórica exige registro de GetReadVar. Adoção permanece **11/12**.
* S2, guarda 7 positivos e 40 recusas. ExitKey 356:15 conserva 377,
  379, 382 e 385. TabCount conserva right e argument. O checksum
  rejeita 2143 omissões simples, mas 1089 passam após recálculo, assim
  como a troca coordenada de declarações e slots. S1, 11 desvios de
  árvore, política, owners, integridade e distribuição. TRAY recusado
  por posição e ID. A verificação externa continua necessária.
* N4 local e multiunidade com 3/4/2/2 PRGs. 240 listas e 218 reusos.
  N2B com 21 recusas e N2C com 12 atuais e duas históricas. N3 com 41 alvos e 210 intervalos de prévia preservados, sem escrita.
* [Evidência cumulativa](regression.json). N1 8/8 em cada perfil,
  18 receitas na continuação histórica, M19 62, RTL 74, Core 112.
  Nos 74 projetos contrib, 301 descobertas, 75 exclusões e 226/226
  elegíveis aceitas. Cinco mutações de sessão rejeitadas. O controle
  S2 separado leu 7/7 respostas genuínas da ABI 15.
* Falhas estritas já presentes em N5, reproduzidas sem mudar as
  asserções. test_operational.py:193 espera classes, runtime_link.py:139
  espera RESULT paginado e cumulative.py:67 diverge em real-gc0.
  A continuação isolada conserva três adições em dirscan e uma adição
  e uma troca U → A em menuto. A campanha completou com essas ressalvas.
  Nenhuma nova falha funcional detectada no painel.

## Decisão e risco transferido

Manter o recurso opcional. O custo de GCC, Clang e binutils se justifica
para diferenciar ofertas indistinguíveis na consulta Harbour. Já eram
dependências do ensaio nativo. Não se adicionou parser de linguagem,
algoritmo de escolha, ABI, schema SQL nem dependência ao indexador.
O recibo exige entradas estáveis, formatos de trace conhecidos e
confiança local. Não autentica o construtor, não previne troca concorrente
com restauração e não inventaria todas as dependências do sistema.
Não usar como previsão de um rebuild ou para editar. Se o link falhar,
não há novo recibo. Uma consulta com ID anterior continua sobre o produto
anterior e exige suas entradas. Não existe seleção implícita do último.

A próxima pergunta de maior valor é como comprovar a origem física de
um membro já compilado sem confundir dois fontes homônimos. Exigiria
evidência própria da produção do archive. Não iniciar esse trabalho,
N7, contratos, análise de valores ou despacho. Preservar ABI 16,
registration e call-relations/2 em seus recortes.
