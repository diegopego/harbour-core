# Quando o Harbour expande um nome e quando acusa circularidade

Experimentos com Harbour 3.2.1dev r2612110204 em Linux GCC, master
c3ab0b9 e fork experimental. O foco é o modo padrão com as regras
embutidas. As seções 35 a 39 de [identity.md](identity.md) guardam o histórico.

## 1. Um separador pode mudar o texto produzido

```harbour
#define ALVO 42
#xcommand CAPTURAR <x> => OutStd( #<x>, hb_eol() )
#xcommand IMEDIATO => CAPTURAR ALVO
#xcommand ADIADO => ; CAPTURAR ALVO

PROCEDURE Main()
   IMEDIATO
   ADIADO
   RETURN
```

IMEDIATO imprime ALVO. O laço de hb_pp_processCommand reconhece CAPTURAR
na mesma passagem. O marcador #<x> transforma a grafia em string.
ADIADO imprime 42. O separador encerra o encadeamento imediato. Quando
o PP processa o comando seguinte, a definição de ALVO já pode atuar.

A posição de ALVO importa. Ele surgiu no resultado do primeiro comando.
Se já estivesse na entrada, as definições poderiam atuar antes mesmo
desse comando. A substituição pode atravessar um separador comum. Veja
[os contraexemplos com TROCAR](../../tests/ast/destino/README.md).
Um ponto e vírgula ao fim da linha física também pode ser continuação.
Não remova automaticamente o separador de uma regra por parecer redundante.

## 2. Ler o estado antes de redefini-lo

```harbour
#define CONTADOR 1
#xcommand GRAVAR <n> => #undef CONTADOR ; #define CONTADOR <n>
#xcommand AVANCAR => ; GRAVAR ( CONTADOR + 1 )
```

No primeiro avanço, GRAVAR recebe ( 1 + 1 ). Removendo apenas o separador
antes de GRAVAR, recebe ( CONTADOR + 1 ). Ao ler o nome novamente o PP
encontra uma autorreferência e acusa E0020, inclusive com limite 8192.

[contar.ch](../../tests/ast/contador/contar.ch) usa #if para decidir
se inclui a si mesmo. A expressão cresce a cada passo. O quinto valor
tem 17 tokens. O #if avalia a condição, sem substituir a expressão por
um literal no texto enviado ao compilador. A variante com uma tabela
de sucessores gera cinco literais. Com o mesmo nome de entrada e -l,
os HRBs das duas variantes coincidiram byte a byte.

## 3. O que RECURSELEVEL controla

```harbour
#pragma RECURSELEVEL(8192)
```

Também funciona `#pragma RECURSELEVEL=8192`. Na linha de comando,
`harbour programa.prg -r:8192` define o limite inicial. Um pragma posterior
pode alterá-lo. O padrão verificado foi 4096. A sintaxe com espaço antes
do número produziu E0024 e o compilador ignorou `-r=2` como opção antiga.

O contador de substituições é compartilhado entre definições, traduções
e comandos. Oito traduções seguidas de um comando exigiram nove operações.
Com limite oito apareceu E0022 no comando final. O .ppt já mostrava a
última substituição porque a verificação ocorre depois de aplicá-la.

| Ensaio com as regras padrão | Resultado observado |
|---|---|
| 4096 ocorrências de V em um array, com V definido como 1 | Compilou |
| 4097 ocorrências do mesmo V | E0020 |
| 4097 ocorrências com limite 4097 | Compilou |
| Contador recursivo correto com limite 3 | Compilou até 5 |
| Contador circular com limite 8192 | E0020 |

O número de substituições difere da profundidade de inclusão, controlada
separadamente por HB_PP_MAX_INCLUDED_FILES. Também difere do número de
linhas físicas. No fluxo normal hb_pp_preprocessToken zera iCycle ao entrar
no processamento de código comum. hb_pp_condCompileIf chama diretamente
hb_pp_processDefine. Assim, com limite 2, três blocos consecutivos
`#if V` / `#endif` falharam no terceiro, embora V fosse apenas 1.
Inserir código comum entre os blocos fez o controle passar.

## 4. A segunda proteção

```harbour
#pragma RECURSELEVEL(8192)
#xtranslate REDUZIR Z => REDUZIR
#xcommand REDUZIR => OutStd( 1 )
PROCEDURE Main()
   REDUZIR Z Z Z
   RETURN
```

Cada tradução consome um Z. O teste gera linhas com 129 e 130 ocorrências.
A primeira compilou. A segunda produziu E0021. Há um contador local,
limitado por HB_PP_MAX_REPEATS (128) mais a quantidade de regras da
família registrada. Na posição examinada, uma tradução registrada permitiu
129 repetições. Acrescentar uma tradução sem uso elevou a margem em um
e confirmou a causa. Esse controle experimental não é uma recomendação.
O limite varia conforme as regras carregadas. Alterar RECURSELEVEL
não altera essa segunda proteção.

## 5. Como investigar um diagnóstico

Use `harbour programa.prg -n -p -p+ -gh` em uma cópia do projeto.
Compare as entradas e saídas no .ppt e confira o resultado no .ppo.
Se a mesma referência volta a aparecer sem progresso, revise a regra.
Se a entrada diminui a cada passo, verifique os dois limites antes de
aumentar o global. Para a refatoração, guarde a configuração, a ordem
das expansões e os diagnósticos. O termo circularidade sozinho não prova
um ciclo.

Com o projeto compilado, execute na raiz em Linux, usando pastas novas.

```sh
python3 tests/ast/contador/provar.py bin/linux/gcc resultados-contador
python3 tests/ast/contador/limites.py bin/linux/gcc resultados-limites
```

As fontes de referência são [pp.txt, item 21](../pp.txt),
[pragma.txt](../pragma.txt), [hbpp.h](../../include/hbpp.h),
[ppcore.c](../../src/pp/ppcore.c) e [cmdcheck.c](../../src/compiler/cmdcheck.c).
