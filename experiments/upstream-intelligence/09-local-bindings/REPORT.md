# Upstream 09 — A qual declaração pertence cada uso de cMessage?

Diego, o Harbour selecionou o parâmetro de `Alert` nos quatro
usos de `cMessage` auditados nessa função e o `LOCAL` de
`hb_Alert` nos seis usos auditados na segunda. Os dois usos
da linha 51 chegam ao mesmo parâmetro por operações distintas.
Na linha 113 a declaração local está comprovada e o papel fica
indeterminado na coleta por referência.

| Função | Declaração selecionada | Linha do uso | Bytes no PRG | Sequência PP | Acesso observado |
| --- | --- | ---: | --- | ---: | --- |
| `Alert` | Parâmetro da linha 28, ID 1 | 47 | [1044,1052) | 67 | Leitura na condição |
| `Alert` | ID 1 | 51 | [1085,1093) | 76 | Escrita no lado esquerdo |
| `Alert` | ID 1 | 51 | [1106,1114) | 80 | Leitura no argumento de `StrTran` |
| `Alert` | ID 1 | 80 | [2062,2070) | 243 | Leitura no argumento da chamada retornada |
| `hb_Alert` | `LOCAL` da linha 87, ID 12 | 111 | [2658,2666) | 335 | Escrita |
| `hb_Alert` | ID 12 | 113 | [2717,2725) | 345 | Indeterminado, referência no `+=` dentro do laço |
| `hb_Alert` | ID 12 | 116 | [2845,2853) | 376 | Escrita |
| `hb_Alert` | ID 12 | 118 | [2952,2960) | 400 | Escrita |
| `hb_Alert` | ID 12 | 123 | [3112,3120) | 429 | Escrita |
| `hb_Alert` | ID 12 | 153 | [4084,4092) | 591 | Leitura no argumento da chamada retornada |

A prova combina a sequência entregue pelo lexer à ação de Bison,
a identidade da expressão e a identidade do `HB_HVAR` devolvido
pela busca que a geração de código realmente executou. Cada
sequência da tabela tem origem física simples com bytes verificados.
As condições e os retornos refletem a compilação dos trechos.
A análise se abstém de afirmar que um ramo foi executado ou de
atribuir efeitos das chamadas a seus argumentos. [Evidência por ocorrência](results/observations.json)

## Controles e universos aferidos

| Universo | Declaração | Ligação de usos | Acesso | Origem física |
| --- | --- | --- | --- | --- |
| `cMessage`, perfil original | 2 acertos | 10 acertos | 9 acertos, 1 indeterminado | 10 simples |
| `cColorHigh`, perfil original | 2 acertos | 6 acertos | 6 acertos | 6 simples |
| `slots.prg`, original | 2 acertos | 5 acertos | 5 acertos | 5 simples |
| `slots.prg`, renomeado | 2 acertos | 5 acertos | 5 acertos | 5 simples |
| `double.prg` | 1 parâmetro | 2 usos ligados, 1 abstenção esperada | 3 leituras | 3 usos expandidos em 2 intervalos |
| `joined.prg` | 1 parâmetro e 1 registro explícito de função | 2 usos ligados | 2 leituras | 2 origens compostas completas |
| `partial.prg` | 1 parâmetro | 1 uso ligado | 1 leitura | 1 origem parcial |
| `invalid.prg` | 2 inserções observadas, unidade rejeitada | Abstenção | Abstenção | Traço disponível para diagnóstico |

Nos quatro universos com avaliação principal por posição
(`cMessage`, `cColorHigh` e as duas versões de `slots.prg`),
houve zero vínculos errados, faltas, extras ou ambiguidades.
A lacuna de acesso em `alert.prg` está individualizada na linha
113. O controle `cColorHigh` ligou as escritas das linhas 55 e
58 e a leitura da linha 80 ao `LOCAL` da linha 30, ID 4. Em
`hb_Alert` ligou as escritas das linhas 128 e 131 e a leitura
da linha 153 ao `LOCAL` da linha 88, ID 13. Fora do gabarito,
o perfil de `alert.prg` observou 66 expressões adicionais, com
59 vínculos, sete abstenções de vínculo e um acesso indeterminado.
O total descreve a coleta, sem estimar precisão fora do gabarito.
[Gabarito](EXPERIMENTS.md) · [Contagens e registros](results/observations.json)

A fixture principal coloca o parâmetro e o `LOCAL` no slot
nativo 1 e usa grafia mista com a mesma forma canônica. A troca
artificial dos IDs foi rejeitada nos cinco usos. A mutação física
trocou quatro bytes em `First` e preservou os usos de `UP09_B`.
O compilador oficial aceitou ambas as versões, gerou o mesmo C
e a execução dos dois controles sintéticos produziu `11,20`.

A primeira coleta de `X := x + 1` alcançou os dois objetos de
expressão e perdeu a leitura do lado direito em
`hb_compExprUseAssign`, quando o Harbour a funde com o lado
esquerdo e libera a expressão descartada. O caminho da expressão
sobrevivente emitiu `HB_P_LOCALADDINT` diretamente. Um teste
adicional observou a fusão já decidida pelo Harbour e o retorno
da busca nativa usada na emissão do opcode. As sequências 7 e 9
passaram a compartilhar um evento de resolução com papéis
físicos W e R. Em cada versão há cinco ocorrências e quatro
eventos nativos de resolução. A fusão foi observada no código
oficial. A comparação de grafias feita internamente pelo Harbour
foi preservada e o coletor associou somente os objetos presentes
na ação executada.

Em `double.prg`, as sequências 11 e 13 remetem ao mesmo
intervalo [87,88). O uso em `Other` gerou o aviso oficial
W0001 e o resolvedor retornou escopo nativo 0. O parâmetro
homônimo de `Source` ficou fora do vínculo. Em `invalid.prg`,
E0003 foi emitido para a segunda declaração, embora o Harbour
tenha inserido seu registro no slot 2. A CLI se abstém para
a unidade inteira.

O controle de junção produziu três junções. Uma chegou ao
registro de `JoinedDemo` e duas chegaram a expressões
separadas por vírgula. A origem parcial de `partial.prg`
retém o byte físico de `A` e a lacuna de `Tail`, embora
o vínculo de leitura com o parâmetro esteja comprovado.
Em `tgetlist.prg`, a regressão confirmou as 32 declarações
explícitas, os três fragmentos de `HBGetList_ReadModal` e o
auxiliar sintético `(_INITSTATICS00001)`. O índice publicado
dessa unidade contém os registros de função. [Provas dos controles](results/observations.json)

## Caminhos nativos e limites

`ParamList` e `VarDef` levam a localização do nome para
`hb_compVariableAdd`. A inserção em `pLocals` comprova a
identidade e a posição do objeto. A categoria declarada é
preservada, inclusive quando parâmetro e local compartilham
a representação `HB_VS_LOCAL_VAR`. O registro de função do 07
identifica o proprietário. Os IDs laterais de variáveis são
retirados antes de `hb_compPCodeTraceOptimizer`, que pode
liberar locais e reutilizar posições. O primeiro ensaio em
`tgetlist.prg` detectou uma colisão de endereço causada por
essa liberação e levou à delimitação da tabela lateral.

`Variable` e `LValue` identificam a folha criada por
`hb_compExprNewVar`. `hb_compExprUseVariable` e a mudança
temporária para `HB_ET_VARREF` conduzem aos geradores
`hb_compGenPushVar`, `hb_compGenPopVar` e
`hb_compGenPushVarRef`. Os wrappers experimentais entregam
a mesma expressão à busca já existente. O descarte e a
liberação encerram a identidade da expressão, inclusive
quando o alocador reutiliza o endereço. A fusão da atribuição
tem uma relação explícita registrada. Outras cópias e
substituições, como a extração de elemento constante de
`hb_compExprUseArrayAt`, podem deixar candidatos sem evento
se a expressão sobrevivente perder a identidade observada.

Buscas de escopo em validação, aliases, otimização de índices ou
seleção de outro caminho de geração não contam como usos.
O observador tampouco transforma a declaração com inicializador
em uma ocorrência de escrita. Blocos, macros, FIELD, MEMVAR,
PRIVATE, PUBLIC, STATIC, chamadas e métodos ficam fora da prova
geral. A instrumentação de variáveis usa o trecho observado da
geração e a CLI sinaliza cobertura incompleta. O menor próximo
teste é observar em `hb_compExprUseOperEq` a emissão de
`HB_P_PLUSEQPOP` e ligar esse evento à referência já comprovada
na linha 113.

## Reprodução e paridade

A/B/C/D coincidiram nos oito perfis, inclusive no status 1
da unidade inválida. A comparação é byte a byte para stdout,
stderr, PPO, PPT e C, com presença, tamanhos e SHA-256
publicados. B/C tiveram retornos do PP e decisões de função
idênticos. Na comparação do traço físico, só se desconsidera
o marcador diagnóstico de reutilização do alocador, como no
08. Nos canais públicos os bytes foram comparados diretamente.

Em uma rodada, o fluxo adicional somou 77.436 bytes, 4.830 de
`alert.prg` e 71.474 da regressão de `tgetlist.prg`.
Duas áreas inicialmente vazias produziram o mesmo JSON.
A validação cobre o build Linux/GCC identificado e os perfis
registrados. Os PRGs reais foram lidos e compilados até C.
A execução de PRGs ficou restrita às duas versões da fixture de controle.
[Base](BASE.md) · [Comparações e hashes](results/observations.json) · [Repetição](results/repeat.json)

Configuração declarada pelo operador — **GPT-6.2 Sol**,
reasoning effort **Medium**, speed **Standard**, **sem subagentes**.

```bash
experiments/upstream-intelligence/09-local-bindings/reproduce.sh
```

Para consultar a declaração de um uso e recuperar os usos de um
ID, execute a CLI com os exemplos abaixo. [Demais consultas](README.md)

```bash
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original use 345
python3 -B experiments/upstream-intelligence/09-local-bindings/bindings.py src/rtl/alert.prg original uses 1
```
