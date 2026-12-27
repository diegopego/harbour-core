# Decisões do Ciclo 6

## 46 · Referências de especificação

Cada registro de `historical-specs.txt` fixa um commit integral e o
diretório de sua especificação. O reprodutor lê o blob desse commit e
compara os bytes do SPEC.md local. A especificação ativa é conferida
com o SPEC.md do Ciclo 6. O teste negativo cria uma cópia adulterada
em área privada. Alterar uma especificação histórica passa a exigir
uma mudança explícita na referência versionada.

## 47 · Protocolo de eventos da VM

O hook privado emite registros lineares em stderr com prefixo
`hbci-vm`, versão 1, sessão, SHA-256 do executável, sequência, ordinal
do envio e tipo. O observador lê somente registros com esse prefixo.
O contrato de payload contempla `begin`, `send-begin`, `pcode`,
`selection`, `body`, `frame`, `send-end` e `end`. A associação
ao C compilado e à ocorrência é verificada pelo adaptador da fixture.
O identificador do evento é o par sessão e sequência. A ordem
síncrona delimita os envios. O validador exige todas as fronteiras e
confere as entradas com as marcas independentes no stdout. Qualquer
divergência recusa a cadeia antes de publicar seleções. O formato usa
campos sem espaços, definidos pelas fixtures e pelos locais observados.

O hash vincula o registro ao artefato medido no ensaio. A autoridade
sobre esses dados depende da VM privada e da receita verificada.
O protocolo pressupõe um único produtor síncrono. Concorrência,
autenticidade de registros importados e um canal dedicado ficam em
aberto. A trilha HRB mantém produtores e observações do ciclo anterior.

## 48 · Coordenadas de bloco

No ABI 7, a posição final inclui a base do corpo copiado do bloco.
O hook acompanha a incorporação oficial ao buffer pai e reutiliza os
pontos de remoção e deslocamento do observador. Um offset final só é
emitido quando o buffer conserva HB_P_PUSHFUNCSYM e o slot correspondente.
Em blocos aninhados, o offset relativo preserva a base do bloco mais
interno. Se o compilador eliminar o opcode ou a relação se perder, a
emissão continua disponível. O gabarito confronta o gc0 com o compilador
oficial e lê os bytes do array e o cabeçalho PUSHBLOCKSHORT. Perfis com
metadados de debug podem inserir um prólogo entre o descritor do bloco e
o corpo copiado. O ensaio confirma o caminho gc0 sem esse prólogo.

## 49 · Código gerado e destino nativo

O build retém nome, bytes e hash do C gerado, slot, símbolo C, linha
na tabela e o identificador do plano hbmk2 se aplicável. As origens
PP detalhadas incluem nós e definições das expansões associadas.
O percurso conserva a seleção de link, a fonte C demonstrada e a
observação de execução como fatos distintos. Os replays experimentais
nativos são compilados e ligados. A execução positiva permanece no
ensaio isolado da VM. A evidência de P-code gc3 é de compilação.

## 50 · Consulta e migração

A resposta bem-sucedida de `path` declara `schema` e `version`.
A paginação reutiliza índice, perfil e snapshot. Uma geração realmente
compartilhada por dois perfis é válida em ambos. Se a geração solicitada
estiver ausente no snapshot mas presente em outro perfil, a resposta
indica os perfis encontrados. O índice obsoleto recusa consulta corrente.
As gerações históricas continuam consultáveis por snapshot explícito.
O formato SQLite permanece compatível. O leitor de eventos de compilação
aceita ABI 4 a 7. A reversão reinstala o pacote anterior e atualiza o perfil.
