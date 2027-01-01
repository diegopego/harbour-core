# Instalação de usuário

## N8 · HBCI 0.19.0, ABI 16

[Instalação, CLI, cliente Harbour e transporte decimal](FLOW.md) ·
[relatório](../native-control-flow/REPORT.md) ·
[consulta independente](../native-control-flow/PROMPT.md).
O comando flow recompila uma unidade confiável. Use somente para
fluxo normal estrutural na geração consultada. As versões e SHAs
das entregas anteriores abaixo identificam seus pacotes históricos.

## S4 · HBCI 0.18.0, ABI 16

[Instalação, CLI, cliente Harbour e guarda](ARCHIVE-EVIDENCE.md) e
[pergunta independente](../s4-archive-evidence/PROMPT.md). Use o
perfil de eventos e um build explícito. A opção --archive acrescenta
evidência de membro no produto instrumentado v4. Sem ela permanece a
consulta direta v3. Verifique a referência externa. Os limites e
comandos abaixo são de versões anteriores.

## S3 · HBCI 0.17.0

Use o [guia de evidência nativa](NATIVE-EVIDENCE.md). A prova de
seleção exige o perfil --native-evidence, build explícito, resposta
hbci.product-provider 3, referência externa e guarda de automação.
Estado 2 e banco 201 requerem área nova. As orientações anteriores de
link por observe-link, linker_selected, contexto de usos e produto 1
ou 2 descrevem o histórico. Planos sem eventos são exploratórios.

## N6 · HBCI 0.16.1, ABI 16

[Construção, CLI e cliente Harbour](PRODUCT-PROVIDER.md) e [pergunta neutra](../native-product-provider/PROMPT.md). Seleção estática no produto indicado. Usar somente com HBP confiável e revisado.

## N4 · ABI 15

[Instalação, consulta de chamadas e cliente Harbour](CALL-RELATIONS.md) ·
[Pergunta neutra](../native-call-relations/DISCOVERY.md). Reindexe em
novo estado. As projeções anteriores mantêm seus limites.

## N3 · ABI 14

Use a [consulta instalada e o cliente Harbour](EXPRESSION-ORIGIN.md) para
seguir um identificador na posição física e a [prévia](RENAME-PREVIEW.md)
para revisar um novo nome de parâmetro ou LOCAL. [Pergunta de descoberta](../native-expressions/DISCOVERY.md).
As seções anteriores à ABI 14 são históricas.

## Entrega nativa 1 · ABI 11

A instalação privada neste branch inclui `declared-type` para consultar
parâmetros formais e LOCAL em PRGs novos. Atualize o índice para recolher
eventos da ABI 11. A [receita de instalação e consulta](../native-declarations/USAGE.md)
inclui CLI por posição, perfil hbmk2, cliente Harbour e procedimento de retorno.

## Histórico da ABI 10

## 80J · ABI 10

`hbci_intl audit --unit utils/hbi18n/hbi18n.prg --name hb_FNameExtSetDef`

[Preparação, exemplo testado, resultado e custo](../80f-80j-native-authority/USAGE.md). A consulta é estática e parcial. A VM privada e a coleta de declarações não integram a instalação. Permanecem bloqueados registro de classes, fluxo, efeitos e edição.

## Instalação após 80E

Use prefixo novo, reindexe e confira observer_abi 10. O pacote privado inclui authority.so e constantes geradas pelo GCC. Para rollback use a instalação e o índice da versão correspondente.

[Preparação, três interfaces e limites](../80a-80e-authority/USAGE.md). A auditoria de Len mantém cinco sítios e cobertura parcial. Exemplos anteriores de rename, classes, fields, efeitos, fluxo e candidatos de despacho são históricos. Essas capacidades dependentes foram retiradas ou retornam lacunas. Permanecem mensagens observadas, sessões explícitas, vínculos e grafo de chamadas. Esta ressalva prevalece sobre o texto anterior abaixo.

Compatibilidade demonstrada em Linux x86-64, Python 3.12, SQLite 3.45,
GCC 13, Bison 3.8, GNU binutils 2.42, GNU Make 4.3, patch 2.7 e Git 2.43.
O verificador exige Python 3.10, SQLite 3.37, GCC 9, Bison 3, GNU Make 4,
binutils 2, patch 2 e Git 2 como pisos técnicos. Clang, readelf e ar são
necessários para o ensaio C opcional. O instalador inspeciona executáveis
em `/bin:/usr/bin`. A CLI instalada é lançada pelo Python de sistema
em `/usr/bin/python3`. Nenhuma etapa usa privilégios administrativos.

Forneça um checkout confiável com o objeto oficial
`4b1fbdf964b8520ccd3a03d710512e50df682f53` e os insumos de compilação
daquela revisão presentes no filesystem. O mesmo checkout que contém
o Marco 20 serve quando atende a essa condição.

```bash
cd /caminho/para/harbour-core
CORE=$PWD
LAB="$CORE/experiments/upstream-intelligence/hbci"
PREFIX="$HOME/.local"
python3 -B "$LAB/install.py" check --compiler-source "$CORE"
python3 -B "$LAB/install.py" install --prefix "$PREFIX" --compiler-source "$CORE"
"$PREFIX/bin/hbci" version
"$PREFIX/bin/hbci" doctor
```

## Pacote local relocável

Depois da construção local acima, gere um pacote em diretório novo.
Transfira-o por um canal confiável junto com seu manifesto. O inventário
detecta arquivos ausentes ou alterados e identifica a revisão oficial,
a versão e a instalação produtora. O manifesto não é uma assinatura.

```bash
BUNDLE=/tmp/meu-pacote-hbci
python3 -B "$LAB/install.py" bundle --prefix "$PREFIX" \
  --compiler-source "$CORE" --bundle "$BUNDLE"
DEST=/tmp/meu-prefixo-hbci
python3 -B "$BUNDLE/install.py" install --prefix "$DEST" --bundle "$BUNDLE"
"$DEST/bin/hbci" doctor
python3 -B "$BUNDLE/install.py" uninstall --prefix "$DEST"
```

O consumidor em Linux x86-64 usa Python, SQLite, Git para identificar
checkouts Git, utilitários de shell e as bibliotecas do ambiente dos
binários fornecidos. O procedimento de construção exige ainda a
toolchain listada acima. O pacote inclui os compiladores, o runtime Python
do HBCI, os CH oficiais e o arquivo `LICENSE.txt` da revisão produtora.
Os avisos de licença aplicáveis aos compiladores e aos CH constam dos
insumos oficiais. A construção local preserva os fontes e o patch
correspondentes no checkout. A demonstração usa pacote local descartável.

Perfis diretos operam sem o checkout produtor. Use `-I "$BUNDLE/include"`
para incluir os CH empacotados. Prefixos com espaços foram testados.
Diretórios de projeto, estado e includes de receitas diretas seguem o
alfabeto suportado pela CLI. Perfis Make, replay nativo e investigação VM
continuam dependendo dos respectivos insumos originais e ferramentas
opcionais. A desinstalação preserva índices e fontes. Para reverter,
reinstale o pacote anterior no mesmo prefixo e atualize o perfil.

A instalação cria `PREFIX/lib/hbci/` e `PREFIX/bin/hbci`. O instalador
protege um executável alheio com o mesmo nome. Uma reinstalação idêntica
reutiliza o release. Para atualizar, execute o instalador da versão nova
com o mesmo prefixo. A ativação troca o link `current` atomicamente.
Releases antigos ficam disponíveis até a desinstalação. Atualize o índice
de cada perfil depois de trocar a instalação. A atividade histórica
continua vinculada à instalação e à receita da coleta.

A CLI mantém os dados em `${XDG_DATA_HOME:-$HOME/.local/share}/hbci`,
com um subdiretório identificado pela raiz canônica do projeto. Passe
`--state-dir /caminho/externo` para controlar essa base. Perfis do mesmo
projeto compartilham SQLite e isolam as gerações por receita. Use o mesmo
`--state-dir` em todos os comandos daquele índice. A CLI inclui o caminho
absoluto na identidade do checkout. Se mover a raiz, inicialize um índice
no novo caminho. Perfis Make exigem as regras e configuração verificadas
da revisão oficial. Perfis diretos recebem caminhos e opções do operador
e descrevem o resultado observado pelo compilador instalado.

```bash
HBCI="$PREFIX/bin/hbci"
"$HBCI" --project "$CORE" --profile core init --make core
"$HBCI" --project "$CORE" --profile core index
"$HBCI" --project "$CORE" --profile core status
"$HBCI" --project "$CORE" --profile core update
"$HBCI" --project "$CORE" doctor --integrity
```

Após rever a história que deseja manter, `prune --keep 3` retém três
snapshots por perfil, remove gerações órfãs e compacta o banco.
`rebuild --replace-index` prepara um índice novo para o perfil selecionado
antes de substituir o banco inteiro do projeto. Todos os perfis
configurados continuam disponíveis para indexação. Reserve espaço para
dois índices durante a reconstrução. Compile e consulte novamente os
perfis após a substituição. Interrupções abruptas podem deixar artefatos
órfãos na área privada. O descarte de gerações remove seus produtos C.
O cache persistente de receitas Make e os releases instalados são
distintos desse histórico.

```bash
"$HBCI" --project "$CORE" prune --keep 3
# Após autorizar a substituição da história do projeto
"$HBCI" --project "$CORE" --profile core rebuild --replace-index
python3 -B "$LAB/install.py" uninstall --prefix "$PREFIX"
```

A desinstalação remove o lançador registrado e os releases pertencentes
ao prefixo. Os dados do projeto armazenados na base externa têm vida
própria e ficam disponíveis para uma instalação posterior. O código da
versão instalada pode ser distribuído por cópia do diretório permanente hbci
e a construção recebe o checkout oficial separadamente.

## Proveniência no candidato 0.6.0

O observador emite ABI 7 e o leitor aceita ABI 4 a 7. Instale o novo
candidato no prefixo privado e execute `update` antes de consultar o
perfil corrente. A troca de release pode marcar o índice anterior
como obsoleto. O histórico continua acessível por `--snapshot` no índice
existente. Para reverter, instale o pacote 0.5.0 previamente guardado no
mesmo prefixo e atualize cada perfil que pretende consultar. A reprodução
`46-50-provenance/reproduce.sh all` inclui os controles de versão,
reinstalação, recuperação e retorno do Ciclo 5.

`path` responde com o esquema JSON `hbci.path` versão 1. A resposta
`profile_mismatch` identifica os perfis conhecidos que contêm a geração
solicitada. `stale` pede atualização antes da consulta corrente.
A opção `observe-runtime --allow-fixtures --trace-vm` usa Linux, namespaces
de usuário e rede e `bwrap`, além dos produtos locais do Harbour.
A reprodução da VM monta a área privada e as bibliotecas de sistema.
Uma falha de contenção interrompe a observação.

## Candidato 0.7.0

O observador emite ABI 8. O leitor aceita ABI 4 a 8. O formato SQLite
permanece em uso e preserva snapshots legíveis. Atualize o perfil para
coletar as evidências novas. Para voltar, instale o pacote anterior
e rode `update` nos perfis ativos. Consulte o histórico de uma
geração ABI 8 com o candidato que oferece esse leitor.
A resposta `hbci.call-graph` versão 1 é experimental.
O [reprodutor e cliente](../51-55-calls/HARBOUR.md) usam prefixos privados.

## S1 · Verificação fora do prefixo

Execute na raiz confiável, com um prefixo novo. Guarde o recibo fora
do prefixo sob controle de quem instala.

```bash
H=experiments/upstream-intelligence/hbci
D=$(mktemp -d /tmp/hbci-private.XXXXXXXX)
python3 -B "$H/install.py" install --compiler-source . --prefix "$D/p" --reference "$D/ref"
python3 -B "$H/install.py" verify --prefix "$D/p" --reference "$D/ref"
"$D/p/bin/hbci" doctor --reference "$D/ref"
python3 -B "$H/install.py" bundle --prefix "$D/p" --reference "$D/ref" --compiler-source . --bundle "$D/dist"
python3 -B "$H/install.py" install --bundle "$D/dist" --prefix "$D/q" --reference "$D/q.ref"
python3 -B "$H/install.py" verify --prefix "$D/q" --reference "$D/q.ref"
```

A construção ou o pacote de origem devem ser confiáveis. A referência
nasce antes da publicação em estágio externo. Um release reaproveitado
não gera referência. Preserve o recibo de cada versão e prefixo. Reative
uma versão com o instalador e insumos originais e confira seu recibo.
Sem referência, doctor dá verificação parcial e verify informa que a
prova está indisponível. Falha de leitura ou divergência impede verified.
O verificador externo não executa o consumidor instalado. O diagnóstico
interno depende do próprio prefixo. A prova cobre os arquivos da versão
ativa, permissões de execução e lançador naquele instante. Não abrange
outros releases inativos, sistema operacional ou mudanças posteriores.
Na versão 0.14.0 use novo estado para índices sem recibo de declaração.
