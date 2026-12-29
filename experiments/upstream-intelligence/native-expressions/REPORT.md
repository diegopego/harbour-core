# N3 · Identidade de expressões no HBCI 0.12.0

**Consulta entregue no recorte.** A CLI instalada segue uma ocorrência
até uma redução, descarte, seleção de símbolo ou vínculo e informa onde a
trilha termina. **Recuperação de prévia entregue no recorte.** Os 25
positivos de N2C foram preservados. Os 16 alvos de Alert passaram nas
mesmas verificações. O resultado é uma proposta para revisão humana.

[Instalação e três interfaces](../hbci/EXPRESSION-ORIGIN.md) ·
[Prévia](../hbci/RENAME-PREVIEW.md) · [Decisões](DECISIONS.md) ·
[Desafio](DISCOVERY.md) · [Oráculo](ORACLES.md) · [Hashes](results/hashes.json)

|Etapa|Estado e limite|
|---|---|
|N3.1 concluída|Base d1e815159084ebfc8a78c35118704c6311ecde83 confirmada no fork. Documentos idênticos em 7b0e7f521d. Denominador, controles e reserva fixados em 823d039044.|
|N3.2 concluída no recorte|955080634e. Cadastro por sessão no retorno ao parser, passos do frontend e baixa. Cobertura parcial das expressões internas.|
|N3.3 concluída|Produto fixado em 303b634bfa852de323ff00c35eb5fdd44e2fd711. ABI 14, origem por posição ou ID, reindexação obrigatória, cliente e prévia de unidade inteira.|
|N3.4 concluída no protocolo|3c3d444522. Programas externos, montagem sem laboratório, supressões, mutações e verificação dos diffs. Revisão independente pendente.|
|N3.5 concluída no recorte|Reinstalação, reversão e compatibilidade medidas. Asserções históricas divergentes permanecem preservadas.|

Modelo, esforço de raciocínio e velocidade desconhecidos. Trabalho sem
subagentes. Sem aplicação nos fontes reais nem execução das aplicações.

## Consulta estática

Em [Alert](results/mutations.json), 51:40 pertence a Alert e 113:56 e
116:43 a hb_Alert. Em cada ID separado aparecem criação de chamada,
entrada de redução e saída String com byte 0a. Em hb_compExprUseFunCall
a redução dos argumentos precede o despacho. O ramo oficial
hb_compExprReduceCHR em src/common/expropt2.c libera parâmetros e nome,
copia o resultado sobre o nó e limpa o temporário. A seleção posterior
do símbolo original não existe nessa trilha. O observador viu o nome
antes disso. Não seguimos o literal até sua eventual emissão.

Na mesma linha 113, coluna 35, o Core emite uma mensagem. Em 27 o
receptor muda de VARIABLE para VARREF em hb_compCheckMethod. As duas
identidades se referenciam. O vínculo no slot 8 de hb_Alert tem acesso
e emissão A. Não se conclui qual implementação executará. A grafia do
seletor sozinha não fecha a prova. A consulta é independente da prévia.

[Corpus](results/fresh.json), semente 187478494670810 após congelamento.
Duas funções Pair em unidades diferentes conservam identidades distintas.
Em reserve.prg 2:11 o argumento variável conserva seleção de símbolo,
em 2:27 há redução. Em pair.prg os caminhos se invertem. A chamada no
braço falso de choice.prg tem descarte explícito. No inédito houve
vizinhas iguais, chamadas aninhadas, comentário sem ocorrência, dois
braços alternados e 41 hexadecimal por três caminhos. Trocar somente o CH
invalidou o índice e após atualização o resultado passou a 42. Na
[outra amostra inédita](results/challenge.json), uma posição em CH
incluído por duas unidades devolveu as duas alternativas.

## Prévia real

[Antes](results/before.json) e [depois](results/after.json) preservam
SHA-256 por arquivo, destinos, tipo de declaração, posições e resultados.
O denominador reúne quatro perfis diretos gc0 separados com include do
Core. O [registro de edições](results/audit.jsonl) inclui papéis,
intervalos, hashes da candidata, diff e três fluxos por alvo.

|PRG em src/rtl|ABI 13|ABI 14|Intervalos ABI 14|
|---|---:|---:|---:|
|savebuff|6/6|6/6|18|
|adir|18/18|18/18|83|
|readkey|1/1|1/1|15|
|alert|0/16|16/16|94|
|Total|25/41|41/41|210|

Os 116 intervalos anteriores e os 94 adicionais foram verificados.
Uma segunda instalação reproduziu intervalos, papéis e hashes dos 41
diffs e candidatas. As contagens de edições acima correspondem a propostas
individuais. Não foram aplicados em conjunto. Em cada proposta aceita
usamos git apply em /tmp e comparação byte a byte com o oráculo externo.
Na [resposta completa de 28:37](results/primary.json), cColorNorm para
cNormal altera 11 intervalos, preserva a homônima e fecha 149 obrigações.
A primeira tentativa após resolver as expressões recusou por falta de
atestado de tipo para o STATIC de módulo em 25:8. Passamos a transportar
a decisão original e a conferir também seus vínculos nas três passagens.

[Perfis separados](results/profiles.jsonl). Em gc3 individual Alert 30:10
passou de recusa para quatro edições. ADir 51:10 manteve quatro.
Em rtl11 com três unidades, Alert 28:37 e ADir 52:10 continuaram recusados
nas duas versões. [Complemento gc0](results/complement.jsonl), três PRGs
fora do Core, uma declaração cada. Pair e reserva passaram de recusa para
duas edições cada. Choice continuou recusado por descarte. A outra
amostra inédita aceitou duas edições e preservou o comentário.

## Tentativas de falsificação

- Retirar os dois pontos de redução em um build isolado preservou o
  fechamento do fluxo. As três ocorrências ficaram unobserved e a
  prévia recusou por três lacunas. Omitir um evento antes da escrita
  também bloqueou. Trocas de IDs, dono e origem com contagem igual,
  mistura de sessões e perda de resultado foram rejeitadas depois de
  recalcular contagem e checksum. As mutações são individuais.
- Trocar o byte de resultado depois de decodificar só a neutra ou só a
  candidata bloqueou a prévia por divergência das transições. A projeção
  confere os vínculos, as transformações e o PP na unidade inteira.
  Cada aceite requer três pares de compilação com a referência.
- N2B repetida com quatro positivos principais e 21 recusas, incluindo
  supressão da candidata, repetição de recibo, colisão e mudança de
  dependência. N2C repetida com a semente 277688668631568, dois positivos,
  duas recusas da ABI 12 e doze negativas atuais, inclusive ativação de PP.
  O perfil direto com descarte continua bloqueado mesmo com a explicação.
- Falhas do ensaio inicial incluíram corrida com a instalação de controle
  e prefixo simbólico invisível dentro de /tmp isolado. Repetidos em ordem
  com o prefixo real. O isolamento antigo da projeção parou em menuto.
  As suítes interrompidas foram executadas de novo separadamente.

## Custos locais

Amostras de Linux x86-64 sob carga concorrente variável. Sem comparação
controlada de velocidade. [Build e controles](results/compatibility.json).
O build privado levou 15,974 s na base e 17,579 s na ABI 14. A referência
tem o mesmo hash. [Índice de Alert](results/index.json) em 146,233 ms,
coleta 6,120 ms, decodificação 38,933 ms, persistência 24,806 ms,
216379 bytes no fluxo. No complemento, 15 consultas CLI em processos
novos tiveram mediana 118,688 ms incluindo inicialização, faixa
84,507–161,559 ms. Pico acumulado de RSS de processo filho 28324 KiB.
O estado do teste fresh ocupou 308320 bytes.

O tempo interno da prévia exclui início da CLI e indexação. Mediana
86,021 ms nos 25 positivos da base, 219,738 ms nesses 25 na ABI 14,
394,389 ms nos 16 recuperados e 255,533 ms no conjunto de 41. No
registro completo de 28:37 foram 400,749 ms, com 118,468, 113,414 e
96,467 ms nos respectivos pares. Os registros individuais incluem
amostras de passagens distintas.

## Compatibilidade e reprodução

As sete recusas do congelamento histórico e seis de autoridade instalada
passaram. O controle monta o pacote ABI 10 e a lista histórica anterior,
sem alterar rules.json, consumidores ou prazos. Controles N1 com ABI
de entrada atual, oito declarações por nível, HBP, conflito, supressão e
paridade oficial/desligado/ligado inclusive inválido. A mesma paridade
foi conferida diretamente em Alert. A atualização recusou o índice antigo
como stale. Reativar a ABI 13 restaurou symbols salvo tempo de consulta.

As asserções originais ainda falham em test_operational.py:193 (classes)
e runtime_link.py:139 (paginação). A igualdade lexical antiga falha em
real-gc0. Em montagem separada, as 18 receitas, duas inválidas, mantiveram
status, saídas e produtos. A comparação integral isolou as quatro arestas
A de FOR EACH já conhecidas e uma alteração adicional em menuto.prg
310:17, de U para A, mesmo alvo, pelo check-method. Não aprovamos a
igualdade antiga. Nos ensaios posteriores isolados, M19 62/62, RTL 74/74,
Core 112/112 e cinco mutações de traço da VM. Armazenamento, distribuição,
proveniência, PP 26–30, pragmas e 226/226 elegíveis em 74 descritores.
Adoção 11/12, pendente registro de GetReadVar.

Na raiz, com o Core construído e dependências do guia disponíveis, use

```bash
lab=experiments/upstream-intelligence/native-expressions
bash "$lab/reproduce.sh" preview
bash "$lab/reproduce.sh"
```

A área temporária é impressa no início. O modo completo foi exercitado
por componentes. O pacote instalado e o índice local são premissas de
confiança. Não há autenticação contra falsificação coordenada. A consulta
não cobre todo nó interno, transformações anteriores ao retorno do
construtor, todas as cópias ou origens compostas sem sítio único. A
prévia só fecha reduções para String com até 64 bytes e testemunho
direto dentro do novo recorte. Não há prova geral de equivalência.
Recomendo revisar cada diff e manter os bloqueios restantes. Nenhuma
mudança no build distribuído. Encerramento em N3.5, sem N4 ou contratos.
