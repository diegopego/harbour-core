# Pacote para sessão independente

Entregue a uma sessão nova apenas esta seção, uma instalação do candidato
e um projeto temporário indexado com o comando de preparação abaixo.
O avaliador guarda o gabarito separadamente. Registre os comandos que a
sessão descobriu, a resposta e o tempo transcorrido.

## Entrada da sessão

> Use a CLI HBCI instalada para explicar quais rotinas podem ser
> afetadas se eu mover Common para outro PRG. Identifique também as
> chamadas físicas repetidas e qualquer ocorrência introduzida por um
> header em Walk. Registre o perfil, o snapshot, os IDs e as lacunas de
> evidência que encontrar. O ambiente já contém um perfil indexado.

## Preparação para o avaliador

Use uma área privada sem espaços nesta preparação. As variáveis abaixo
apontam para o executável instalado, a cópia privada das duas unidades
e do CH e a raiz do estado externo.

```bash
"$hbci" --project "$project" --state-dir "$state" --profile app init --mode 0 --file main.prg --file other.prg
"$hbci" --project "$project" --state-dir "$state" --profile app index
```

Copie `fixtures/main.prg`, `fixtures/other.prg` e `fixtures/graph.ch`
para `$project`. Forneça à sessão apenas a entrada, os caminhos e o
nome do perfil. Guarde [o gabarito](DISCOVERY-EXPECTED.md) fora do
contexto da sessão avaliada.
