# Contrato do índice vivo

O esquema SQLite v17 preserva as entidades do Upstream 16 necessárias à
prova ao vivo. A unidade lógica é o caminho absoluto do PRG. O perfil é o
SHA-256 da receita serializada canonicamente. A revisão de um documento
é o SHA-256 de seus bytes. A execução reserva um ticket monotônico e tem
um identificador aleatório próprio. Uma geração válida materializa os
fatos de um ticket e pode ocupar o ponteiro ativo daquele par
unidade/perfil. Identidades nativas são locais à execução. A identidade
pública de uma declaração usa a forma `geração:identidade`.
[Contrato do 16](../16-architecture-index/CONTRACT.md)

## Produção e transporte

O observador é privado do executável experimental de processo único.
A ação de parâmetro formal na gramática oficial passa a identidade de
origem até o ponto de inserção do `PHB_HVAR`. As ações `Variable` e
`LValue` carregam a identidade do token para a expressão nativa. O
mesmo caminho que gera o push ou pop chama o observador com o ponteiro
retornado por `hb_compVariableFind`, o slot, o escopo e o proprietário.
A consulta R/W usa esses eventos. A grafia e as coordenadas verificam a
consistência e localizam a ocorrência física. A ligação vem do objeto
selecionado pelo compilador.

No PP, o observador associa a faixa de bytes ao token original na
criação. Cópias do PP começam sem origem direta. Troca de valor e
liberação descartam a associação. A tabela lateral guarda os bytes e
o ID do arquivo e libera cada entrada com o token. A expressão tem
entrada lateral até a desalocação. Os objetos de função e parâmetro são
registrados no escopo nativo e retirados antes da otimização de slots ou
durante a destruição. A busca nessas tabelas é linear. A ativação é por
variáveis locais ao subprocesso. O restante do processo recupera a
memória em falhas. As estruturas e assinaturas públicas do Harbour
são preservadas.

O TSV v1 tem início com identificador da execução e fase `compiler-prg`,
eventos com strings em hexadecimal, resultado nativo, contagem e
checksum FNV-1a de 32 bits do corpo e rodapé com status. O coletor
persiste separadamente o status do processo, stdout, stderr, tamanho e
SHA-256 do transporte, e tamanho e SHA-256 de C/PPO/PPT. A importação
valida a reserva, a receita, o estoque de IDs e o ciclo de vida de cada
ID usado. Ela rejeita as arestas pendentes, origem incompatível,
fechamento ausente, opções efetivas divergentes, status inválido e
produto ausente. O checksum detecta dano de transporte. A área
temporária e o produtor são locais e confiáveis.

## Entrada e atualidade

A CLI direta executa um PRG com `-m -n -q0`, um modo C, includes e
defines explícitos, regras embutidas e saída C/PPO/PPT para a área.
`LC_ALL=C` e `TZ=UTC` formam a lista de ambiente enviada ao Harbour.
`HARBOURCMD`, `CLIPPERCMD` e `INCLUDE` ficam ausentes. A CLI fixa
`__DATE__`, `__TIME__` e `__TIMESTAMP__` por defines oficiais e registra a
aplicação observada. Respostas `@arquivo`, CLP, configuração implícita
de hbmk2 e API de buffers ficam fora da receita. O perfil incorpora
executável, versão, plataforma, diretório, ordem das entradas e
identidade da instrumentação e das regras. O manifesto da execução
inclui o argv exato, com os destinos particulares dos produtos.

O `hb_pp_FileNew` fornece as tentativas que o PP oficial fez. Para
cada abertura que teve êxito, o observador usa `pread` no mesmo
descritor, sem deslocar a posição consumida pelo PP. O fluxo transporta
a fotografia integral do arquivo, dividida em fragmentos de 1 KiB.
O importador calcula o hash e o compara com os bytes no caminho atual.
O observador também confere dispositivo, inode, tamanho, mtime e ctime
no fechamento. Uma tentativa que retorna `ENOENT` ou `ENOTDIR` fica
registrada e deve continuar ausente. Se aparecer um CH que teria
precedência, a consulta se abstém antes da próxima compilação. O
consumidor verifica apenas os caminhos observados pelo PP.

O mecanismo segue links simbólicos como o filesystem local e compara
o alvo com os metadados do descritor observado. Uma troca de inode ou
uma alteração de ctime pode invalidar mesmo com os mesmos bytes.
A prova usa arquivos regulares, caminhos UTF-8 reportados pelo PP,
argumentos de caminho no alfabeto documentado pelo CLI e opções de
nome de arquivo padrão do build Linux. Erros de acesso na revalidação
geram `desconhecido`. Entradas virtuais e callbacks exigem outro
manifesto. O observador limita cada fotografia a 16 MiB.

A publicação usa `BEGIN IMMEDIATE`. Fatos, dependências, tentativas
negativas e ponteiro são confirmados juntos. O ticket anterior ao
ativo é rejeitado mesmo com a mesma revisão. A reimportação do ticket
ativo com selo e entradas iguais é idempotente. A importação revalida
antes de inserir e novamente antes do commit. A consulta lê uma
transação SQLite coerente, verifica o perfil persistido, o binário,
os hashes e metadados dos arquivos e os candidatos ausentes. Uma
janela de corrida permanece entre a última observação do filesystem
e o commit ou a entrega da resposta. Arquivos diferentes também são
lidos em momentos diferentes. SQLite garante atomicidade do índice.
Um snapshot coordenado do filesystem seria uma prova adicional.

A resposta histórica usa somente a geração solicitada e recebe
`histórico`. O estado `atual` diz respeito à revisão e ao perfil. Se a
posição estiver fora da cobertura, `binding` fica `desconhecido` mesmo
com geração atual. A consulta atual sem seletor se abstém quando há
mais de um perfil ativo para o PRG. Linhas e colunas são base 1 em bytes
com LF como separador. Os intervalos absolutos são `[início,fim)`
base 0. IDs, dependências e posições têm chaves, restrições e índices
no [esquema](schema.sql). A consulta comum abre somente a projeção e
as dependências da geração. `--details` recupera a proveniência
compacta sem reler o fluxo bruto.

## Fronteiras semânticas

A prova cobre parâmetros da lista formal e usos simples que chegam
aos ganchos nativos de push/pop com identidade física comprovada.
Origens descartadas, tokens gerados pelo PP, abreviações de nomes
com bytes divergentes, posições de linhas normalizadas sem mapa
direto, referências por endereço, otimizações especiais e corpos
de blocos podem ficar sem prova. LOCAL, STATIC, `PARAMETERS`, escopos
avançados do PP e renomeação ficam fora do recorte de vínculos. A
inversa enumera ocorrências observadas na geração.

A fase observada é a compilação de PRG. C-compacto `-gc0` e C-real
`-gc3` são perfis com emissão verificada no ponto nativo.
`-gc1` (normal) e `-gc2` (verbosa) existem no compilador oficial.
C embutido, assembler e despacho dinâmico ficam fora dos vínculos
observados. O macrocompilador usa lexer e gramática próprios.
Compilação dinâmica por `HB_COMPILEBUF` ou `HB_COMPILEFROMBUF`,
carga de HRB e execução na VM demandam suas próprias evidências.
Os produtos C e P-code demonstram emissão.
[Macros](../../../src/macro) · [Compilação por API](../../../src/compiler/hbcmplib.c)
· [Carga e execução de HRB](../../../src/vm/runner.c)
