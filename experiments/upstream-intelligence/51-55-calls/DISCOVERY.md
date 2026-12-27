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
e do CH e a raiz do estado externo. Copie `fixtures/main.prg`,
`fixtures/other.prg` e `fixtures/graph.ch` para `$project`.

```bash
"$hbci" --project "$project" --state-dir "$state" --profile app init --mode 0 --file main.prg --file other.prg
"$hbci" --project "$project" --state-dir "$state" --profile app index
```

Forneça à sessão apenas a entrada, os caminhos e o
nome do perfil. Guarde [o gabarito](DISCOVERY-EXPECTED.md) fora do
contexto da sessão avaliada.

## Segunda tarefa para a mesma avaliação

Prepare outro perfil com o PRG abaixo, em gc0, com o nome de arquivo
`reserved.prg`. A instalação e o estado seguem os passos anteriores.

```harbour
FUNCTION Reserved()
   RETURN {|| {|| ReservedLeaf() + ReservedLeaf() } }

STATIC FUNCTION ReservedLeaf()
   RETURN 12
```

> No perfil da reserva, identifique as duas ocorrências de ReservedLeaf.
> Mostre o que liga cada ocorrência física ao bloco interno e ao código
> emitido. Explique o primeiro elo que a ferramenta não consegue provar.
> Descubra o procedimento de consulta na interface instalada e registre
> os passos para repetir a resposta.

O avaliador compara essa resposta separadamente da tarefa do grafo.
