# Upstream 11 — STATICs e acessos por referência

Os sete usos de `s_lNoAlert` em `Alert`, `hb_Alert` e
`__NoNoAlert` vinculam-se à mesma STATIC de módulo, declarada na
linha 25. São quatro leituras e três escritas. Com
`-undef:HB_CLP_UNDOC`, a declaração, os sete usos e a PROCEDURE
ficam fora do fluxo ativo do pré-processador.

Em `alert.prg:113`, o compilador emite `HB_P_PLUSEQPOP` sobre a
referência de `cMessage`, comprovando leitura e escrita desse alvo.
O primeiro `cString` tem vínculo e emissão de referência, com efeito
indeterminado. O segundo tem vínculo e leitura como argumento de
`hb_CStr`. Essa classificação vale nos dois perfis. [Dados por ocorrência](results/observations.json)

## STATIC de módulo

A declaração `S1` tem intervalo físico `[730,740)` e sequência PP 7.
Todos os usos abaixo retornaram o mesmo `HB_HVAR` vivo, com escopo
efetivo `HB_VS_GLOBAL_STATIC` (48) e posição nativa 1.

| Linha | Função | Bytes no PRG | PP | Seleção | Acesso |
| ---: | --- | --- | ---: | ---: | --- |
| 37 | Alert | [898,908) | 38 | 2 | R |
| 38 | Alert | [922,932) | 42 | 3 | W |
| 41 | Alert | [977,987) | 53 | 4 | R |
| 95 | hb_Alert | [2438,2448) | 288 | 5 | R |
| 96 | hb_Alert | [2462,2472) | 292 | 6 | W |
| 99 | hb_Alert | [2517,2527) | 303 | 7 | R |
| 159 | __NoNoAlert | [4189,4199) | 611 | 11 | W |

`VarDef` fornece a sequência do identificador por meio do transporte
de localização do 07. `hb_compVariableAdd` insere em `pStatics`
no quadro atual. Com `-n`, o quadro de arquivo é `pDeclFunc` e
tem `HB_FUNF_FILE_DECL`. O observador registra a inserção e distingue
o quadro de módulo do proprietário de função. A busca oficial percorre
a função corrente e pode alcançar o quadro de arquivo. Ela soma
`iStaticsBase` no ramo de STATIC e aplica `HB_VS_FILEWIDE` quando
alcança o quadro global. A coleta usa o objeto devolvido ao gerador
e guarda o resultado nativo da posição.

A identidade do objeto em `pStatics` permanece viva entre funções
e encerra antes de `hb_xfree` em `hb_compFunctionKill`. A tabela de
LOCALs do 09 conserva seu encerramento anterior à otimização dos
locais. Os IDs são laterais e têm validade por unidade e perfil.
Na variante B, os mesmos sete usos tinham posição física e acesso,
com lacuna de vínculo. Em C, os sete têm vínculo e acesso corretos,
zero ocorrências extras no gabarito e sete origens simples. O PP de
`sem-undoc` entrega zero tokens com origem nas oito linhas do
gabarito de STATIC, e o registro de `__NoNoAlert` também desaparece.

## STATIC de função

| Declaração na fixture | Proprietário | Posição em pStatics | iStaticsBase | Posição selecionada | Usos certos |
| --- | --- | ---: | ---: | ---: | ---: |
| shared | módulo | 1 | 0 | 1 | 7 |
| count | UP11_A | 1 | 1 | 2 | 3 |
| count | UP11_B | 1 | 2 | 3 | 3 |

A fixture e sua mutação têm 13 vínculos e 13 acessos corretos cada
uma. A troca artificial dos IDs de `count` errou os seis vínculos
homônimos e preservou os sete de módulo. O Harbour aceitou um parâmetro
`shared` em `UP11_Shadow`. O uso nessa função selecionou o parâmetro.
A mutação de um `count` preservou a estrutura de vínculos e a origem
dos outros registros. As duas execuções oficiais produziram
`11,2;13,110;14,3;12,120;77`.

As três inicializações da fixture foram observadas separadamente com
seleção de destino no auxiliar `(_INITSTATICS00003)`. Cada destino
gerado conserva a sequência física da declaração e o ID do objeto já
inserido. Em `alert.prg`, o auxiliar existe no perfil original, com
zero escritas de inicialização observadas para a declaração sem
inicializador. Em quatro atribuições da fixture, o Harbour fundiu a
leitura da direita com a escrita da esquerda. A prova combina a
relação de fusão do 09, a seleção da expressão sobrevivente e o
consumo observado para atribuir R e W aos sítios físicos distintos.

## Linha 113 e controle de referências

| Ocorrência | Bytes | PP original / sem-undoc | Declaração | Gerador | Acesso |
| --- | --- | --- | --- | --- | --- |
| cMessage | [2717,2725) | 345 / 308 | LOCAL da linha 87 | PUSHLOCALREF, PLUSEQPOP | RW |
| primeiro cString | [2734,2741) | 349 / 312 | LOCAL da linha 90 | PUSHLOCALREF | ? |
| segundo cString | [2786,2793) | 365 / 328 | LOCAL da linha 90 | leitura de variável | R |

No ramo de variável de `hb_compExprUseOperEq`, o gerador emite a
referência do operando esquerdo, guarda seu recibo experimental,
gera o lado direito e emite o opcode escolhido pelo compilador.
No perfil original, o recibo 1 corresponde à expressão 39 e a
`HB_P_PUSHLOCALREF` no deslocamento 154 de hb_Alert. A emissão
de `HB_P_PLUSEQPOP` no deslocamento 189 conserva o recibo 1.
A referência do primeiro `cString` tem recibo 2 e deslocamento 160.
Em `sem-undoc`, as respectivas posições são 91, 126 e 97.
Esses deslocamentos pertencem ao pcode em geração.

O caso `HB_P_PLUSEQPOP` em `hvm.c` e o caminho de C em
`gencc.c`/ `hb_xvmPlusEqPop` desreferenciam o penúltimo item da
pilha, usam seu valor na soma e escrevem o resultado de volta.
Os PRGs reais foram compilados até C. A coleta mede a operação
emitida e o vínculo com o alvo.

Em `oper.prg`, `x := y` observou W e R. Em `X := x + 1`,
o caminho `HB_P_LOCALADDINT` preservou os dois papéis físicos.
Em `x += UP11_Argument( @y )`, o recibo consumido pertenceu a
`x`. Tanto `@y` no lado direito quanto `@x` na chamada isolada
permaneceram indeterminados quanto a leitura e escrita. A retirada
dos eventos de consumo do avaliador preservou os vínculos das
STATICs e devolveu a abstenção nas referências.

## Validação, cobertura e limites

A, B e C coincidiram nos 12 perfis em status, presença, tamanho,
SHA-256 e bytes de stdout, stderr, PPO, PPT e C. A unidade inválida
conservou status 1. B e C coincidiram nos retornos do PP e registros
do lexer e das funções. A trilha de origem de B e C coincide
desconsiderando apenas o marcador de reutilização do alocador,
conforme o controle do 09. Os canais públicos foram comparados
integralmente. A linha 113 em B continha dois acessos indeterminados.
Os dez vínculos de `cMessage` e seis de `cColorHigh` permaneceram.

Foram preservados os controles de slot, fusão, duplicação do PP,
junção e contribuição parcial. Em `tgetlist.prg`, a regressão dirigida
conservou 32 funções ou procedures explícitas, a origem composta de
`HBGetList_ReadModal` e o auxiliar de inicialização. A CLI se abstém
com revisão errada, evento omitido ou unidade inválida.
[Base e versões](BASE.md) · [Gabarito](EXPERIMENTS.md) · [Repetição](results/repeat.json)

Os números de exatidão se referem às ocorrências do gabarito.
O observador cobre os caminhos especificados da geração de código.
Os efeitos de chamadas, métodos, codeblocks, macros, MEMVAR e FIELD
continuam fora da prova geral. Outros opcodes de operação composta
ficam sem regra de consumo neste spike. O menor teste seguinte seria
instrumentar e aferir `HB_P_PLUSEQ` em uma expressão cujo resultado
também é usado, com uma segunda referência no operando direito.

Configuração declarada pelo operador — **GPT-6.2 Sol**, reasoning effort
**Medium**, speed **Standard**, **sem subagentes**.

```bash
experiments/upstream-intelligence/11-static-bindings/reproduce.sh
python3 -B experiments/upstream-intelligence/11-static-bindings/hbstatic.py src/rtl/alert.prg original declaration S1
```

[Comandos dos dois perfis e consultas por posição](README.md)
