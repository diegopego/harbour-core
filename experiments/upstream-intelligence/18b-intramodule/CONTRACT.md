# Contrato da coleta e consulta

## Perfil, identidade e posição

A unidade lógica é o caminho absoluto do PRG. Cada receita direta
tem um SHA-256 de seus parâmetros, binário, instrumentação e regras
embutidas. A revisão é o SHA-256 dos bytes observados. Um ticket
monotônico e um identificador de execução separam coletas. Uma
geração é o ticket validado e promovido. O serviço publica
uma identidade nativa como `geração:identidade` no banco daquela
sessão. Trate IDs como opacos e locais à área. Não compare números
de duas áreas ou gerações.

Linhas e colunas são base 1 em bytes separados por LF. Intervalos
absolutos são semiabertos base 0. A origem acompanha o documento da
ocorrência, inclusive CH quando o observador consegue prová-la.
`binding` pode ser `comprovado` ou `desconhecido`.
`origin` em escopos indica origem `comprovada` ou `incompleta`.
O proprietário lexical de um uso pode diferir do proprietário da
declaração e aparece em `lexical_owner`. Referências têm papéis
R, W, RW, A ou U, respectivamente leitura, escrita, leitura e
escrita, endereço e acesso indeterminado. A não informa o efeito
do chamado. A posição de declaração inicializada tem metadado
`initialization` e fica fora da contagem de usos. Expansões sem
posição única possuem evidência opcional sem entrar nessa contagem.

Chamadas distinguem `call` e `function_ref`. Um símbolo selecionado
com destino não comprovado aparece com `destination: null`, sem
atribuir destino entre unidades ou na VM. O catálogo de rotinas
admite origem incompleta quando existe declaração nativa. O
catálogo de capturas inclui o quadro detentor, a declaração,
o slot negativo do descritor e o slot da tabela de emissão quando
observado. Uma ocorrência de uso pode apontar a um descritor
mantido no pai ou ancestral do quadro de uso.

## Transporte

TSV v3 inicia com UUID e fase `compiler-prg`. Strings livres vão
em hexadecimal. O rodapé sela contagem, checksum FNV-1a e status.
O manifesto retém a receita, caminhos de produtos, argumentos,
status, tamanho e SHA-256 do fluxo e dos produtos, e SHA-256 dos
diagnósticos. O consumidor valida versão, existência, integridade,
contexto, opções efetivas, ciclo de vida de IDs, referências
pendentes, intervalos e compilação válida. O checksum detecta
corrupção acidental. Produtor e área de trabalho são locais e
confiáveis.

O grafo de origem do PP é acíclico e preserva a ordem dos operandos
do join. Eventos físicos apontam um intervalo verificado. Eventos
argument, literal, define, translate, command e join apontam os
insumos observados. Um insumo nulo registra uma ponta não
capturada. O segundo insumo de define, translate ou command identifica
o gatilho observado quando disponível. A trilha detalhada retém
os ancestrais dos fatos sem origem física única. O prefixo `pp-`
marca identidade de evidência, sem estabelecer um novo vínculo.

`--details` abre a proveniência da geração. As coleções
`origin_graph`, `incomplete_origins` e `symbols` usam números
nativos locais àquela geração. `native_events` distingue R/W/A,
a decisão M em caminho de operação composta ou incremento,
a seleção Q de introspecção de formal e a transferência de uma
leitura por redução. Esses registros podem representar decisões
anteriores à emissão. Uma mesma posição pode ter mais de um evento.

## Persistência e atualidade

SQLite `user_version=182` guarda tickets, histórico, ponteiro ativo,
dependências, ausências, escopos, declarações, ocorrências, capturas,
chamadas e lacunas. Versões anteriores são rejeitadas explicitamente.
O importador usa `BEGIN IMMEDIATE`, verifica atualidade antes e depois
da inserção, rejeita tickets anteriores à geração ativa e aceita
reimportação idempotente do mesmo selo. Uma rejeição preserva a
última geração válida. A CLI usa código 2 e estado `inválido` para
falhas de coleta/importação e inclui diagnóstico de compilação quando
disponível.

O observador obtém os bytes do descritor que o PP abriu e verifica
seu estado no fechamento. Revalida-se conteúdo, inode e metadados,
binário, configuração e cada candidato de include ausente. Um CH
prioritário novo invalida a geração. Uma leitura de SQLite observa
uma transação coerente. Arquivos são revalidados individualmente e
permanece uma janela entre o fim da revalidação e a entrega.

Estados de consulta incluem `atual`, `desatualizado`,
`desconhecido` e `histórico`. Sem contexto inequívoco, ou com
entradas divergentes, consultas atuais se abstêm. O histórico
pode ser lido com `--history` mesmo após edição, e o ID antigo
jamais identifica a geração corrente. A cobertura é sempre
`parcial`. Uma inversa vazia descreve somente a geração consultada.
