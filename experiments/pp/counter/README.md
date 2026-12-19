# Contador nativo de expansões

**Decisão** — preservar como experimento. A incorporação ao compilador
continua em aberto. O [patch](counter.patch) reproduz a alteração do branch
local `experiment/spike-pp-counter` em `32226e8c55` sobre a revisão
`867e3ca90a60c2b32b3b23442bc8d0f4853bd8b0`.

A hipótese era que o mesmo mecanismo de `__FILE__` e `__LINE__` poderia
produzir um valor diferente a cada expansão. O patch registra
`__COUNTER__` como DYNVAL, guarda um inteiro sem sinal em cada estado do PP
e o zera em `hb_pp_reset()`. A expansão emite o valor antes do incremento.

## Reprodução

Na raiz do fork, em Linux com GCC, GNU Make, Bash, Git, patch, tar,
Python 3, Bison e M4, execute:

```bash
bash experiments/pp/counter/run.sh
```

O histórico local precisa conter a revisão de controle. O script extrai
duas cópias em /tmp, aplica o patch somente à segunda, compila ambas,
executa os dois testes e remove as cópias ao sair. O padrão é quatro
tarefas de compilação. Use `JOBS=8` para mudar esse número. Não é preciso
trocar de branch, instalar o compilador ou ter o branch do spike.

## O que conferir

- [check_counter.py](check_counter.py) compara o HRB do spike com literais
  no controle, preservando arquivos e linhas. Um include continua a série,
  um ramo inativo não a consome e o segundo módulo do CLP recomeça em zero.
  A contagem segue as expansões, inclusive as descartadas por outro comando.
- [check_indirect.py](check_indirect.py) exercita 128 combinações de
  comandos e traduções por cenário. Com `__LINE__`, os dois compiladores
  produzem 9 e 10. Com `__COUNTER__`, o spike produz 0 e 1. As variantes
  de cada cenário devem gerar HRBs idênticos.

A [seção 93 do diário](../../../doc/ast/identity.md#93--diretivas-que-instalam-diretivas-e-o-instante-da-expansão)
explica por que duplicar uma captura pode repetir um número ou gerar dois.
Os testes usam nomes completos. Faltam avaliar colisões com identificadores
existentes e o comportamento no limite do contador. O número não serve
como identidade persistente de um símbolo. O patch não cria uma API pública
de callbacks.
