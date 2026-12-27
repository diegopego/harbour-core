# Decisões do Ciclo 5

## Compatibilidade e proveniência

A ferramenta, o ABI do observador, o compilador instalado e o projeto
analisado têm identidades próprias. A versão do produto não decide a
compatibilidade de fontes. As regras Make são verificadas antes do replay.
A construção local conserva a igualdade de tabelas e tokens Bison e
recusa entradas divergentes da revisão oficial fixada. Perfis diretos
permitem indexar PRGs editados com o compilador instalado.

Os binários de VM e hbmk2 preexistentes têm hashes observados e origem local.
A verificação da árvore oficial é uma evidência independente. A VM privada
usa fixtures e ambiente reduzido, com área descartável e timeout. Isso
delimita o ensaio e não constitui contenção de processos ou sandbox de
sistema operacional. O transporte textual instrumentado continua conforme
as [decisões do ciclo 4](../36-40-runtime/DECISIONS.md#transporte-dos-eventos-da-vm).

## Distribuição local

O produtor parte do checkout verificado, empacota os dois binários e
outros arquivos necessários a partir do prefixo privado e registra
SHA-256 por arquivo. O caminho absoluto de instalação é reconstruído
no destino. O instalador continua disponível para construir a partir
do checkout. O pacote inclui a licença do projeto e os CH oficiais,
sem binários versionados. A execução de um instalador ou binário
requer confiar no produtor. Hashes detectam mudança relativa ao manifesto
recebido e não autenticam a sua origem.
