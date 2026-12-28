# Consultar uma declaração com o HBCI

No checkout deste branch, instale em prefixo privado. O instalador verifica
o Core contra a revisão oficial fixada e compila dois executáveis locais.
Requer Linux x86-64, Python 3.10+, SQLite 3.37+, GCC, binutils, Bison, patch,
Make e Git. Consulte [INSTALL.md](../hbci/INSTALL.md) para distribuição.

```sh
core=$PWD
prefix="$HOME/.local/hbci-native-declarations"
state="$HOME/.local/share/hbci-native-declarations"
python3 -B "$core/experiments/upstream-intelligence/hbci/install.py" install \
  --prefix "$prefix" --compiler-source "$core"
"$prefix/bin/hbci" version
```

Em seguida, substitua as quatro primeiras variáveis pelos dados do seu
programa. A posição aponta para o **identificador na declaração**, com
linha e coluna em bytes contadas a partir de 1. O PRG precisa estar
dentro da raiz selecionada e o estado fora dela. Caminhos absolutos
dentro do projeto também são aceitos.

```sh
projeto=/caminho/do/projeto
prg=src/programa.prg
linha=12
coluna=10
perfil=meu-w1
hbci="$prefix/bin/hbci"
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" \
  init --file "$prg" --warnings 1 -I "$core/include"
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" index
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" \
  declared-type --at "$prg" "$linha" "$coluna" --details
```

Acrescente `-I` e `-D` da receita e use `--warnings 3` se esse for o
perfil desejado. Para HBP, use as opções capturadas por hbmk2. Passe um
executável hbmk2 confiável, construído para a plataforma, usando o
subconjunto de receitas reconhecido pelo HBCI.

```sh
perfil=meu-hbp
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" \
  init --hbp aplicativo.hbp --hbmk2 "$core/bin/linux/gcc/hbmk2" \
  --harbour-include "$core/include"
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" index
"$hbci" --project "$projeto" --state-dir "$state" --profile "$perfil" \
  declared-type --at "$prg" "$linha" "$coluna" --details
```

Também é possível obter o ID por `symbols --unit "$prg"` e consultar
`declared-type --id "$id"` no mesmo perfil e geração. A consulta retorna
`explicit` para a produção que reconheceu um tipo, `absent` para a
produção vazia, `unknown` quando falta evidência e `conflict` quando a
posição aponta para várias declarações observadas. Um perfil
desatualizado devolve `state=stale`. Rode `update` após editar PRG, CH ou
receita ou ao trocar a instalação. Altere opções de perfil com
`init --replace` antes de atualizar. Índices ABI 10 precisam de nova
coleta para esta consulta. IDs de gerações antigas expiram para
`declared-type` e podem ser obtidos novamente pelo índice atual.

O campo `token` usa o nome do token Bison do compilador, como
`AS_NUMERIC`. `parser_code` indica o valor da produção; uma produção
vazia e `AS ANYTYPE` podem compartilhar o código interno. O tipo
escrito pode divergir do tipo usado no registro interno. A saída
`--details` inclui a invocação e a trilha disponível dos extremos da
sintaxe de tipo. Os intervalos de arquivo começam em zero e excluem o
limite final. O recorte atende parâmetros formais e LOCAL com
identidade indexada. Expansões podem deixar a origem física
indisponível. Membros, retornos, tipos inferidos, consultas por uso e
provas gerais sobre PP ficam fora do recorte.

## Cliente em Harbour

Compile o [client.prg](client.prg) com hbmk2 e passe no momento de uso os
mesmos argumentos da CLI. O cliente executa somente a consulta HBCI.

```sh
work=$(mktemp -d /tmp/hbci-client.XXXXXXXX)
"$core/bin/linux/gcc/hbmk2" \
  "$core/experiments/upstream-intelligence/native-declarations/client.prg" \
  "-o$work/client" -gtcgi -quiet
"$work/client" "$hbci" "$projeto" "$state" "$perfil" "$prg" "$linha" "$coluna"
```

## Prompt neutro

> Use o HBCI instalado para consultar a declaração na posição que informei
> sob o perfil indicado. Informe o dono, o que o compilador observou sobre
> o tipo escrito e a evidência disponível. Se o índice estiver
> desatualizado, atualize-o antes de responder.

Para retornar ao perfil de instalação antigo, use o executável do
prefixo anterior ou execute novamente seu instalador ABI 10 apontando
para o mesmo prefixo privado. Mantenha um diretório de estado separado
se quiser preservar snapshots atuais nas duas instalações. Nenhuma
etapa instala um runtime Harbour global.
