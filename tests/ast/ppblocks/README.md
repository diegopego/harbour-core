# Blocos com estado mantido pelo pré-processador do Harbour

Experimento com Harbour 3.2.1dev r2612110204. As regras são arquivos .ch
comuns. Python apenas automatiza os testes. Nada precisa ser instalado no
compilador. Use uma cópia desta pasta com a ferramenta padrão no PATH.

```sh
hbpp main.prg -w
cat main.ppo
harbour main.prg -n -gh -p -p+
hbmk2 main.prg -gtstd -quiet
./main
hbmk2 cotacao.prg tarifas.prg -gtstd -quiet
./cotacao
```

Para reproduzir a bateria em Linux, escolha uma pasta de saída nova.

```sh
python3 provar.py "$(dirname "$(command -v harbour)")" resultados
```

## 1. Dar nomes e fases a blocos SEQUENCE

[blocos.ch](blocos.ch) intercepta as grafias demonstradas abaixo.
[main.prg](main.prg) contém o exemplo executável com BREAK e RECOVER USING.

```harbour
#include "blocos.ch"
PROCEDURE Main()
   BEGIN SEQUENCE NAMED Pedido
      ESTADO
      BEGIN SEQUENCE NAMED Item
         ESTADO
      END SEQUENCE NAMED Item
      ESTADO
   END SEQUENCE NAMED Pedido
   VERIFICAR BLOCOS
   RETURN
```

O PP transforma cada ESTADO em uma chamada OutStd com dois textos literais.
A definição PP_PILHA evolui assim, com o topo à esquerda.

| Após o comando | Conteúdo da definição |
|---|---|
| Início | VAZIA |
| Abrir Pedido | CORPO, Pedido, VAZIA |
| Abrir Item | CORPO, Item, CORPO, Pedido, VAZIA |
| Fechar Item | CORPO, Pedido, VAZIA |
| Fechar Pedido | VAZIA |

RECOVER muda só a fase do topo para TRATAMENTO. ALWAYS muda para FINAL.
[escopo.prg](escopo.prg) abre um bloco anônimo dentro de RECOVER e volta
ao tratamento externo. A inclusão de um novo par de tokens no início da
definição não exige uma regra para cada profundidade.

O separador inicial permite expandir a pilha antes de regravá-la. O marcador
`<@>` evita reaplicar as regras ao comando nativo emitido. Para comparar
nomes, PP_SAIR instala temporariamente um #xcommand que reconhece o nome
esperado repetido. A combinação do nome esperado com o informado cai na
regra de erro se forem diferentes. #xuncommand remove a regra temporária.

O PP percorre inclusive as cláusulas que a execução pode pular. Ele não
executa BREAK nem recupera o erro. A VM faz isso. A versão escrita à mão
[nativo.prg](nativo.prg) produziu o mesmo HRB que main.prg com -l, sem
números de linha. Só o código de demonstração ESTADO imprime as fases.
Não existe pilha auxiliar de nomes na aplicação.

## 2. Selecionar uma função por escopo sem criar blocos na VM

[precos.ch](precos.ch) guarda nomes de funções. Em [cotacao.prg](cotacao.prg),
COM PRECO empilha uma escolha, COTAR emite uma chamada direta e FIM PRECO
restaura a anterior. Os delimitadores deixam apenas separadores na saída.
O valor de cada chamada continua sendo calculado pela aplicação.

| Entrada | Chamada gerada | Resultado |
|---|---|---|
| Primeiro COTAR 100 | Varejo( 100 ) | 100 |
| COTAR 100 interno | Atacado( 100 ) | 80 |
| Último COTAR 100 | Varejo( 100 ) | 100 |

O mesmo mecanismo pode selecionar uma rotina de log ou um validador local.
Se a escolha depender de dados em execução, a seleção precisa ocorrer no
programa. Um IF de Harbour não condiciona o PP. Um #if pode fazê-lo.

## Limites observados

- Use uma instrução por linha e os delimitadores explícitos da demonstração.
  Um END genérico não desempilha. O teste limite.prg demonstra o erro de
  estado. A experiência não cobre BEGIN SEQUENCE WITH, ENDSEQUENCE,
  abreviações nem todas as sintaxes aceitas pelo compilador.
- VERIFICAR BLOCOS e VERIFICAR PRECOS são verificações explícitas. O exemplo
  não registra um evento automático de fim de arquivo ou de função.
  Uma inclusão compartilha o estado do módulo.
- Os nomes passam pelas regras ativas do PP. Reserve ANONIMO para blocos
  sem nome e evite nomes de macros e colisões com os identificadores
  internos. As duas pilhas são independentes. Não verificam a ordem
  relativa de fechamento de construções de famílias diferentes.
- A representação copia a lista a cada nível. As restrições de expansão
  e de tamanho do PP continuam valendo. Não usar como validador geral de
  projetos existentes. Experimente em módulos que optem por incluir o .ch.
