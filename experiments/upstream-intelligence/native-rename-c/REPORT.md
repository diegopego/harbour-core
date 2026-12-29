# N2C · Prévia instalada com expansão independente

**25 de 41 declarações** passaram de recusa para prévia na amostra fixa.
A ABI 13 aceita uma expansão delimitada de constante numérica. Exige
prova para a unidade inteira e mantém o bloqueio da ação antiga.
[Guia](../hbci/RENAME-PREVIEW.md) · [Desafio](RESERVED.md) ·
[Gabarito](ORACLES.md) · [Decisões](DECISIONS.md) · [Manifesto](results/manifest.json)

## Cinco resultados

|Etapa|Resultado|
|---|---|
|C1 concluída|Base 174ee0ec66a8e10e4278a88466c7ff88eb87d801. Reproduzidas quatro prévias diretas e 21 recusas de B. Critérios, alvo e reserva fixados em 0e6e3f889b antes da implementação.|
|C2 concluída no recorte|O PP original atesta a entrada, a regra instalada e o literal de saída. O parser atesta a exclusão de nomes de chamada. Contadores independentes da escrita fecham a trilha.|
|C3 concluída|Pacote 0.11.0 fixado em 99a060a95afc97b3eed2df8a36ea1791c59ae07c. A CLI compara relações físicas nas três passagens, cada uma com referência e observador.|
|C4 concluída|Três sementes, cada uma com dois positivos inéditos, dois vetos equivalentes da ABI 12 e doze negativas na ABI 13. Testes externos em 7facbfcbe2.|
|C5 medida|Instalação, atualização, reversão e controles executados. Mínimo atingido. Permanecem incompatibilidades históricas documentadas abaixo.|

O primeiro commit eb38ad2336 conservou SPIKE-MAIN.md e SPEC.md com
blob 3d385f17d31cf03722741518422d8e72910d8e62. Modelo, esforço e
velocidade desconhecidos. Sem subagentes ou revisão cega.

## Alcance em fontes reais

[Antes](results/before.json) e [depois](results/after.json) incluem os
mesmos hashes, posições e destinos. Cada unidade usa um perfil direto
gc0 com include do Core. Todas as declarações PARAMETER e LOCAL com
tipo atestado foram consultadas. Na ABI 12 o primeiro veto em todas foi PP.

|Arquivo em src/rtl|ABI 12|ABI 13|Disparos por prévia aceita|
|---|---:|---:|---:|
|[savebuff.prg](results/savebuff.json), primário|0/6|6/6|3|
|[adir.prg](results/adir.json)|0/18|18/18|5|
|[alert.prg](results/alert.json)|0/16|0/16|—|
|[readkey.prg](results/readkey.json), reserva|0/1|1/1|10|
|Total|0/41|25/41| |

Ganho de 61,0 pontos percentuais nesta amostra dirigida, sem estimativa
para a árvore inteira. Foram 116 intervalos em propostas separadas.
Cada diff foi aplicado por git apply a uma cópia descartável e conferido
byte a byte. Fontes reais intactos, sem execução. No primário,
__XSaveGetChar.cSaveScreen 49:26 para ProposedVariable mudou quatro
intervalos, fechou 32 obrigações e preservou três usos da constante
HB_GTI_COMPATBUFFER definida em hbgtinfo.ch. A reserva mudou 15 intervalos.

Os [perfis originais](results/profiles.jsonl) foram repetidos à parte.
Em gc3 de B, Alert.cColorHigh 30:10 continuou recusado e ADir.aDir
51:10 passou com quatro intervalos. No perfil rtl11 gc0 de Alert, ADir
e AChoice, ambas as ABIs recusaram por haver três unidades. Nas consultas
gc0 individuais do denominador, Alert.cColorNorm 28:37 para cNormal
continuou recusado e ADir.nDirLen 52:10 para nEntries passou com quatro
intervalos. As posições foram verificadas por declared-type antes da prévia.

Em Alert o PP já fecha, mas a coleta independente mostra Chr(10) em
51:40, 113:56 e 116:43 e __enumIsFirst em 113:35 sem resolução observada.
O acesso de cString em 113:27 tem emissão A e papel U. A redução de
chamada permite excluir um nome pelo parser, mas não preenche lacunas
de resolução ou de papel. Esse veto conservador afeta as duas rotinas.
Em [paths](results/paths.jsonl), a nova exclusão permitiu a chamada com
argumento por referência que B recusava. Duplicação e join permanecem vetados.

## Contraprovas e custo

[Entrada e respostas](results/fresh.json) da semente 277688668631568.
A mesma instalação aceitou 136107598500153 e a nova 57437800438445.
O parâmetro mudou quatro intervalos e o LOCAL três por semente. Cliente
Harbour e CLI receberam o projeto em execução e produziram o mesmo diff.
O oráculo conferiu CRLF, UTF-8, homônimos, textos e duas posições na linha
por git apply. A consulta não viu o laboratório nem os gabaritos.
O hash do estado e dos arquivos de trabalho ficou intacto fora dos
testes que deliberadamente mudam as entradas.

- A omissão de pp-output antes do fechamento conservou a estrutura e o
  checksum, mas divergiu do contador do produtor. Uma saída composta
  (73), stringização, duplicação, junção e substituição não têm a prova
  exigida. Uma regra acionada só pelo destino também foi recusada.
- A troca de gatilho preservou o valor 73 e a contagem, mas alterou a
  relação de PP. A troca de duas leituras de mesma largura mudou o alvo
  de [199,208) de [55,64) para [88,97). Nenhum diff liberado.
- Substituir a candidata pela neutra falhou na projeção das expansões.
  Repetir o recibo no controle direto falhou por ausência de recompilação
  independente. Mudança só no CH transitivo após o baseline invalidou
  a consulta. Perfil, PRG e CH direto também foram adulterados em B.
- Nos controles diretos reexecutados em ambas as versões, quatro positivos
  em -w1 e -w3 e 21 negativas por versão. Captura, macro, IIf descartado,
  colisão, perda de vínculo e selo ausente bloquearam a prévia. FOR EACH
  preservou a declaração e o enumerador como dois intervalos editáveis.

Uma amostra por consulta aceita no Core, sem indexação ou início da CLI.
Mediana de 70,939 ms, faixa de 63,565 a 80,621 ms. Medianas dos pares
baseline, neutra e candidata de 16,329, 16,111 e 16,257 ms. São seis
processos de compilação por aceite. Nas seis prévias sintéticas com PP
os tempos ficaram entre 42,775 e 46,920 ms. São medidas locais com
outras suítes em andamento, sem garantia de latência. Uma segunda execução
do modo preview confirmou 25 aceites e 116 intervalos, com mediana de 59,032 ms.

## Compatibilidade

A referência oficial 4b1fbdf964b8520ccd3a03d710512e50df682f53 manteve
o mesmo SHA-256 nas duas instalações. O release ad7fdbbf10ce4ba207d152ca
recusou como stale o índice de 3ee8c176b5428be37fd4727e. A reativação
do release 12 restaurou symbols, descontado query_ms. Sete negativas de
congelamento na montagem histórica e seis de autoridade instalada.
O teste histórico usa o pacote ABI 10 e oculta laboratórios posteriores.
O controle N1 adapta em /tmp somente a ABI de partida da mutação.
Paridade oficial, desligado e ligado em dois níveis e no caso inválido.
Oito declarações por nível, cliente, HBP, conflito, omissão e supressão
exercitados. PP 26–30, pragmas, distribuição, proveniência e armazenamento
passaram. Lote com 74 descritores e 226/226 PRGs elegíveis. Adoção 11/12,
pendente o registro de GetReadVar.

**Histórico incompatível.** Preservadas as asserções originais.

1. regression.py para em test_operational.py:193, que espera classes
   em tgetlist.prg. queries.py mantém authority.class_registration.
2. runtime_link.py:139 procura next_candidate_offset igual a 1.
   project.py retorna candidatos incompletos sem próxima página.
3. A igualdade da projeção lexical antiga falha em real-gc0. No ensaio
   separado, paridade de produtos, saídas e status em 18 receitas, duas
   inválidas. A alternativa direta ForVar de B conserva a localização do
   enumerador. As quatro arestas A adicionais aparecem em dirscan.prg
   57:13, 91:16 e 121:16 e menuto.prg 305:13. Sem outras diferenças
   na projeção comparada. Isso não aprova a igualdade original.

O ensaio posterior em montagens temporárias isolou as expectativas de
classes. M19 62/62, Core 112/112, RTL 74/74, controles de link e cinco
mutações de traço da VM em fixtures. O histórico de B documenta as mesmas
incompatibilidades. Nenhuma simulação retirada foi reativada.

## Reprodução

Na raiz, com o Core já construído, Linux, GCC, Bison, hbmk2, Python,
Git, patch e bwrap com namespaces habilitados, execute um dos modos.

```bash
lab=experiments/upstream-intelligence/native-rename-c
bash "$lab/reproduce.sh" preview
bash "$lab/reproduce.sh"
```

O primeiro instala e mede os casos de prévia. O segundo inclui também
reprodução de B, reversão, N1 e histórico. A área privada é impressa no
início. O modo completo foi exercitado por componentes. O ensaio de
adulteração do manifesto deve permanecer separado das consultas.
Após interrupção, as instalações foram reconstruídas em /tmp. O teste
histórico de B precisou de prefixo próprio para preservar os caminhos
absolutos dentro da montagem isolada.

Para experimentar o alvo primário sem executar a aplicação, use o
[guia de instalação](../hbci/RENAME-PREVIEW.md) e, com cli e area definidos,

```bash
cmd=("$cli" --project "$PWD" --state-dir "$area/state" --profile savebuff)
"${cmd[@]}" init --mode 0 --file src/rtl/savebuff.prg -I "$PWD/include"
"${cmd[@]}" index
"${cmd[@]}" rename-preview --at src/rtl/savebuff.prg 49 26 --to ProposedVariable
```

A ampliação é limitada a constantes numéricas com prova física integral.
Não edita CH, não cobre todos os perfis nem demonstra equivalência
comportamental. A prova depende da integridade do frontend e da instalação.
Recomendo manter a recusa onde faltam papéis, resolução ou origem e
revisar os diffs manualmente. Encerramento em C5. N3 e 91–95 suspensas.
