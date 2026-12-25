# Upstream 10 — Consulta de evidência para o Codex

Use a CLI quando a pergunta for **a qual declaração este uso pertence?**
ou **de quais trechos veio este nome registrado?**. Nos casos aferidos,
ela devolve os vínculos observados e separa as alternativas de perfil.
Para localizar grafia, o `rg` basta e foi mais rápido em todas as
consultas medidas. A resposta da CLI depende dos instantâneos de 08/09,
dos arquivos verificados e da configuração histórica do caso. Ela não
comprova a configuração atual de compilação nem cobre o Core inteiro.
Diego pode executar a consulta abaixo da raiz do checkout.

```bash
python3 -B experiments/upstream-intelligence/10-codex-queries/hbq.py bind src/rtl/alert.prg --profile original --at 51 4
```

## Exatidão e abstenção

| Caso | Resultado da CLI |
| --- | --- |
| `cMessage` em 51:4 e 51:25 | Os dois pontos ligam ao parâmetro de `Alert` em 28:17, com W em [1085,1093) e R em [1106,1114) |
| Inversa dos dois `cMessage` | Quatro usos para o parâmetro e seis para o LOCAL de `hb_Alert` em 87:10. Em 113:10 o vínculo está comprovado e o acesso é `?` |
| Homônimos `cColorHigh` | Três usos observados para cada LOCAL, com donos e intervalos distintos |
| `s_lNoAlert` e `cString` | Em 37:7 há R e abstenção sobre o STATIC. Em 113:27 há vínculo com o LOCAL de `hb_Alert` e acesso `?`. O segundo `cString` da linha, em 113:79, tem R |
| Caso reservado `nPos`, consulta em 60:70 | LOCAL de `Alert` em 33:10, com W em 59:17 e R em 60:33 e 60:70, conforme a anotação prévia |

O caso reservado foi escolhido e aferido pelo mesmo agente. Na
unidade `alert.prg` do perfil original, o traço contém sete usos sem
vínculo comprovado e dois com papel de acesso indeterminado.
Esses totais descrevem as lacunas da unidade. O motivo no ponto
consultado indica se a própria ocorrência tem uma lacuna. O evento
nativo de referência em 113:10 e em 113:27 preserva `?` sem
deduzir um efeito pelo `+=` ou pela chamada. [Gabarito prévio](EXPERIMENTS.md) · [Verificação](results/verification.json)

## O nome registrado e a expansão

`HBGETLIST_READMODAL` é a FUNCTION estática registrada, com
três fragmentos em ordem de valor do PP. O mesmo ponto físico
do CH contribui para conjuntos diferentes por perfil.

| Perfil de tgetlist.prg em 08 | Fragmentos físicos ordenados | Inversa do CH 128:74 |
| --- | --- | ---: |
| `original` | HBGetList no PRG 71:14 [2652,2661), _ no CH 128:74 [5563,5564), ReadModal no PRG 78:11 [2754,2763) | 31 |
| `sem-c53` | HBGetList no PRG 71:14 [2652,2661), _ no CH 128:74 [5563,5564), ReadModal no PRG 80:11 [2836,2845) | 23 |

As cadeias nativas de expansão recuperam as grafias da classe na
implementação `METHOD` ativa, na linha 146 ou 148 conforme o perfil.
A inversa física no nome da implementação retorna
`sem_registro_observado` nos dois casos. `--detail` mostra
as arestas publicadas e suas posições de expansão, separadas dos
fragmentos físicos que forneceram os bytes. A inversa do CH foi
conferida por conjunto de nomes contra a auditoria de 08. O escopo
é tgetlist.prg em cada perfil. A consulta de variáveis de 09 nessa
unidade devolve `perfil_somente_registro_de_funcoes`. [Auditoria de 08](../08-composite-origins/results/tgetlist.tsv) · [Verificação](results/verification.json)

## Comparação reproduzível

A executou ripgrep 14.1.0 com recorte pelos arquivos pertinentes,
busca sem distinção de caixa quando apropriada e componentes
do nome composto. B executou a CLI em Python 3.12.3. Tanto A
como B usaram saída humana em stdout. A saída da CLI inclui
escopo, caminho, intervalos e limites. Os comandos integrais,
contagens, códigos de saída e amostras estão publicados. Cada
comando foi aquecido e executado sete vezes por rodada, em duas
rodadas, cronometrando o subprocesso com captura de stdout.
As faixas de latência abaixo são o mínimo e o máximo das medianas
das duas rodadas, arredondados a um decimal. [Comandos e contagens](results/comparison.json) · [Tempos](results/timing.json)

| Pergunta | A candidatos / pertinentes | B candidatos / pertinentes | Bytes stdout A / B | Medianas A / B (ms) |
| --- | ---: | ---: | ---: | --- |
| Usos de cMessage em Alert | 12 / 4 | 4 / 4 | 397 / 736 | 1,9–2,0 / 30,5–31,0 |
| Usos de cMessage em hb_Alert | 12 / 6 | 6 / 6 | 397 / 849 | 2,0 / 31,0–31,1 |
| Usos de nPos em Alert | 8 / 3 | 3 / 3 | 235 / 646 | 1,9 / 30,2–30,7 |
| Fragmentos de ReadModal, original | 40 / 3 | 3 / 3 | 1594 / 425 | 3,8–3,9 / 33,1–33,6 |
| Inversa do CH, original | 68 / 32 | 31 / 31 | 3173 / 3131 | 4,2 / 34,3–35,3 |
| Fragmentos de ReadModal, sem C53 | 40 / 3 | 3 / 3 | 1594 / 424 | 3,8–3,9 / 32,9–33,0 |
| Inversa do CH, sem C53 | 68 / 24 | 23 / 23 | 3173 / 2373 | 4,2 / 33,7 |
| s_lNoAlert no ponto | 8 / 1 | 1 / 1 | 273 / 404 | 2,0 / 30,5–30,6 |
| Grafia do separador no CH | 1 / 1 | 31 / 31 | 51 / 3131 | 1,6–1,7 / 33,4–34,7 |

As unidades de contagem variam com a pergunta. Para variáveis elas são
correspondências textuais ou usos observados. A declaração e as linhas
de contexto ajudam a inspeção. Para a inversa do CH, cada METHOD
pertinente em A é um candidato a inspecionar e a própria regra é
um item pertinente de apoio. Em B contam registros observados.
Na última pergunta B repetiu a mesma contribuição física em 31
registros. A trouxe só a grafia necessária.

Nenhuma abordagem perdeu candidatos esperados nos recortes e nenhuma
emitiu vínculo falso explícito. A trouxe posições textuais para todos
os casos. A classificação de papéis, os vínculos e os registros
resultantes sob cada perfil exigem evidência adicional à saída do
`rg`. B comprovou todos os fatos estruturados do gabarito e emitiu as
duas abstenções esperadas, sem abstenções incorretas. A saída textual
não expressou essas duas abstenções. A leitura manual dos homônimos
de `cMessage` é viável em um único PRG e a saída textual foi menor
nesses casos. Já o nome composto exigiu inspecionar componentes da
regra e distinguir as alternativas em dois arquivos. O experimento
mede a recuperação de evidência pelos comandos. Uma sessão de Codex
pode usar contexto e leitura para ir além da saída literal de A.

Os tempos incluem abertura dos dados, verificação e inicialização
dos processos. Não foi medida a construção dos dados, nem o tempo
humano, os tokens, os créditos ou a produtividade do Codex.
Os prompts independentes estão prontos e o piloto permanece
pendente. [Prompts](PILOT.md) · [Rubrica](RUBRIC.md)

## Confiabilidade, reprodução e próximo passo

Os testes usaram leituras substituídas em memória. PRG alterado,
include alterado com PRG intacto, include ausente, perfil inexistente,
arquivo válido fora dos dados, ponto sem ocorrência, unidade
inválida e registro removido produziram saída 2 e motivo
estruturado. O modo histórico devolveu o offset publicado sob
divergência, com linha quando registrada e sem inventar coluna.
As fixtures confirmaram duas expansões sobre um intervalo físico
e o compartilhamento de um evento nativo por ocorrências distintas.
[Controles](results/verification.json) · [Contrato e atualização dos dados](README.md)

A reprodução conferiu bytes de arquivos rastreados, locais e
ignorados, status, índice e HEAD. As duas áreas inicialmente
vazias produziram os mesmos resultados determinísticos e os
tempos foram registrados à parte. O inventário conferiu 869
arquivos ignorados. O checkout partiu do Upstream 09 publicado
em `e1c58494665b0360153fcf8b773b3642810a1892`. A atualização
da especificação foi registrada em commit separado e coincide
byte a byte com a cópia de 10. [Especificação](SPEC.md) · [Reprodutor](reproduce.sh)

O menor próximo passo é executar o par de sessões do piloto em
um mesmo checkout e medir se o acesso aos vínculos melhora a
resposta com o orçamento definido. Os números deste spike sustentam
um teste de utilidade nesse recorte. Uma extensão de cobertura ou
um índice persistente precisariam de evidência própria.

A configuração declarada pelo operador foi **GPT-6.2 Sol**, reasoning
effort **Medium**, speed **Standard**, **sem subagentes**.
