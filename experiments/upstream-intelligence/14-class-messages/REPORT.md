# Upstream 14 — Classes, métodos e mensagens

Em `src/rtl/tgetlist.prg:206`, o Harbour emite **`NPOS` com zero
argumentos, `SETTLE` com um e `_NPOS` com um**, nessa ordem.
As três operações são `HB_P_SENDSHORT`. A expressão da direita é
avaliada antes de concluir a atribuição. As três ocorrências físicas
têm receptores `Self` abreviados com identidades próprias. A cadeia
de construção de `HBGetList` liga o `AddMethod` de `Settle`
à função estática `HBGETLIST_SETTLE`. O destino do envio de 206
depende do despacho da VM. [Resultados](results/summary.json)

| Ordem física | Bytes do seletor | PP | Expressão / receptor | Símbolo | Ordem de operação |
| --- | --- | ---: | --- | --- | ---: |
| 206:9, `nPos` à esquerda | [6102,6106) | 3021 | 397 / 398 | `_NPOS` | 81 |
| 206:19, `Settle` | [6112,6118) | 3025 | 399 / 400 | `SETTLE` | 80 |
| 206:29, `nPos` à direita | [6122,6126) | 3029 | 401 / 402 | `NPOS` | 79 |

A seleção dos três objetos de símbolo ocorreu na ordem física.
A escolha de `_NPOS` veio de `hb_compGenMessageData`, que insere
o sublinhado. O fragmento físico do seletor continua sendo `nPos`.
Os primeiros dois-pontos dos três receptores ocupam
`[6100,6101)`, `[6110,6111)` e `[6120,6121)`.
Bison entrega essas ocorrências ao observador pela localização da
expressão receptora. O lexer nativo entregou o identificador
sintético `SELF`. A leitura usa o caminho sem lista de parâmetros.
Um envio com parênteses vazios também pode emitir zero argumentos,
como `o:Value()` na fixture. A contagem de argumentos por si só
deixa em aberto a natureza do membro em execução.

| Perfil | Sítio | Mensagens em ordem de operação |
| --- | --- | --- |
| Original | 163:6 e 163:16 | `SETTLE(2)`, `_NPOS(1)` |
| Original | 184 | Ramo inativo |
| Sem C53 | 163 | Ramo inativo |
| Sem C53 | 184:6 e 184:16 | `SETTLE(1)`, `_NPOS(1)` |
| Ambos | 206:9, 206:19 e 206:29 | `NPOS(0)`, `SETTLE(1)`, `_NPOS(1)` |

## Construção e instalação

1. A expansão de `CREATE CLASS HBGetList` da linha 71 entrega
   o nome da classe como primeiro argumento de `HBClass():new`.
   A operação 1 fornece o valor armazenado no LOCAL de ID 2.
   O argumento stringificado conserva a raiz física `[2652,2661)`.
2. A expansão de `METHOD Settle` da linha 82 emite `AddMethod`
   na operação 4 e usa o mesmo LOCAL como receptor. A lista
   nativa do envio liga a expressão 21, primeiro argumento
   `"Settle"`, à expressão 22, segundo argumento
   `@HBGetList_Settle()`. O seletor stringificado tem raiz
   `[2865,2871)`. O vínculo com o LOCAL vem dos eventos de
   seleção dos objetos de declaração, em escrita e leitura.
3. A referência, expressão 10 no fluxo do 13, selecionou o
   símbolo 9 no evento 40. A seleção antecedeu a associação de
   registro à STATIC 11 no evento 616. A leitura final confirmou
   a associação no evento 1117.
4. O PP entregou o nome da referência na sequência 228. A
   declaração aceita chegou na sequência 4936. As duas carregam
   os fragmentos `HBGetList` da linha 71, `_` de
   `include/hbclass.ch:128` em `[5563,5564)` e `Settle`
   da linha 82. O PP registrou a expansão da declaração na
   linha **656**. Essa linha aciona a expansão e os três
   fragmentos estabelecem de onde vieram os bytes do nome.
5. O primeiro elemento do array no quarto argumento de
   `AddMultiData`, operação 50, conserva `nPos` da declaração
   `VAR` em 136:8, `[4581,4585)`. O receptor do envio de
   instalação do atributo usa o LOCAL da construção da classe.
   A operação registra o código de instalação compilado.

A regressão de `HBGETLIST_READMODAL` manteve a sequência 2733 e os
fragmentos `HBGetList` de 71, `_` de `hbclass.ch:128` e
`ReadModal` de 78. A linha 206 tem essa STATIC como proprietária
lexical, o que permite identificar `HBGetList` como classe
lexical. A evidência cobre o código emitido para construir a
classe e instalar métodos. Os programas reais ficaram no estágio
de C. [Dados consultáveis](results/observations.json.gz)

## Despacho e controle de categorias

A fixture oficial executou o mesmo `o:Value()` em `Through`
com `LeftBox`, `RightBox` e `ChildBox`, com resultados
`L R C`. Um quarto resultado `C` veio de `::Value()` em
`LeftBox:ViaSelf`, com receptor dinâmico `ChildBox`.
Editar só o retorno de `LeftBox:Value` produziu `X R C C`
e preservou as associações das três implementações. A consulta
mantém `dynamic_target` nulo, inclusive onde a classe lexical
é conhecida.

Na fixture `kinds`, o executável oficial produziu `11 12 M M`
com o espaçamento padrão de `OutStd`. A chamada direta a
`Target` e a referência `@Target()` usam a mesma STATIC
da linha 9. Os outros dois `Target` são seletores, incluindo
o que veio do literal da tradução em 2:39. O construtor oficial
de `Eval` cria o envio com seletor sintético `EVAL` e leva
a referência `@Target()` para o receptor. O identificador
físico `Eval` pertence à sintaxe anterior à conversão.

Em `dbedit.prg:97`, `oBrowse` é receptor da atribuição
`_SKIPBLOCK(1)` no corpo de `dbEdit`. O argumento é a
expressão que constrói o bloco. Dentro do bloco 1, a chamada
direta `Skipped()` (PP 249) mantém o vínculo com a STATIC 4
em 367:17, confirmado entre os eventos 87, 453 e 513 do 13.
`nRecs` resolve para o parâmetro próprio `P1`, e `lAppend`
para o LOCAL 20 de `dbEdit`, com descritor de captura 1.
O instante de execução do bloco depende do programa.

## Validação

| Unidade e perfil | Ocorrências com origem física | Expressões de envio / receptores | Símbolos | Operações observadas / confirmadas | Referências de método / instalações comprovadas | Receptores sem origem física |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| minimal | 13 | 13 / 13 | 10 | 13 / 13 | 2 / 2 | 1 |
| dispatch original | 22 | 22 / 22 | 7 | 22 / 22 | 4 / 4 | 4 |
| dispatch editado | 22 | 22 / 22 | 7 | 22 / 22 | 4 / 4 | 4 |
| kinds | 8 | 9 / 9 | 7 | 9 / 9 | 1 / 1 | 1 |
| invalid | 1 | 1 / 1 | 1 | 1 / 0 | 0 / 0 | 0 |
| tgetlist original | 558 | 564 / 564 | 130 | 564 / 564 | 31 / 31 | 21 |
| tgetlist sem C53 | 248 | 252 / 252 | 93 | 252 / 252 | 23 / 23 | 10 |
| dbedit | 46 | 49 / 49 | 34 | 49 / 49 | 0 / 0 | 6 |

As contagens de expressão e símbolo são locais ao perfil.
O recorte com gabarito físico teve **20 acertos, zero erros,
extras, faltas ou abstenções**. As demais ocorrências medem
cobertura. As lacunas de seletor físico nos perfis válidos são
conversões de `Eval`. Referências e instalações são relações
distintas, embora as contagens coincidam nestas expansões.
As duas associações homônimas trocadas e a instalação com a
aresta de referência retirada produziram abstenção ao refazer
as relações. A CLI recusou o dado alterado, unidade inválida,
perfil ausente e revisão incompatível. A unidade inválida
emitiu evento intermediário e terminou com E0002.

Em oito perfis, A/B/C coincidiram no status e nos bytes de
stdout, stderr, PPO, PPT e C, incluindo presença, tamanho e
SHA-256. B/C também coincidiram nos retornos do PP, registros
de lexer, funções, variáveis, STATICs, blocos, referências e
chamadas. A comparação da trilha de origens usa a mesma
exclusão do marcador diagnóstico de reuso do alocador do 13.
A ausência do fluxo de variáveis na unidade inválida é lida
como fluxo vazio pelo avaliador herdado do 13. A comparação
deste spike verifica a presença do arquivo separadamente.
As duas áreas vazias produziram a mesma projeção e o inventário
conferiu 869 arquivos ignorados. [Repetição](results/repeat.json)

## Alcance

O observador usa objetos vivos da árvore oficial, localizações
do Bison, relações nativas de argumentos e o símbolo que a
geração selecionou. As liberações encerram IDs. As cópias
genéricas instrumentadas carregam arestas próprias. As
medições publicadas não exercitaram uma cópia de envio que
exigisse transportar identidade entre objetos. Posições de
receptores complexos podem ficar em sequência de PP sem
intervalo físico. A stringificação nova cobre um único
identificador que mantém seus bytes. Os caminhos com macros,
instalação fora das expansões aferidas, blocos estendidos e
`HB_P_PLUSEQ` permanecem fora do gabarito. O menor teste
seguinte é uma fixture que force uma cópia nativa de um envio
com receptor aninhado, para verificar a aresta no consumidor
e a abstenção quando a cópia perde a identidade.

Configuração declarada pelo operador · **GPT-6.2 Sol**, reasoning effort
**Medium**, speed **Standard**, **sem subagentes**.

```bash
lab=experiments/upstream-intelligence/14-class-messages
"$lab/reproduce.sh"
python3 -B "$lab/hbmsg.py" src/rtl/tgetlist.prg original at 206
python3 -B "$lab/hbmsg.py" src/rtl/dbedit.prg original at 97
```

[Base e ligação](BASE.md) · [Consultas](README.md) · [Gabarito](EXPERIMENTS.md)
