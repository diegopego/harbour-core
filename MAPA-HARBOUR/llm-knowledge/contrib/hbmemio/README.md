# contrib/hbmemio · Lote 01

Arquivos em memória acessíveis por operações de arquivo. Siga HBP para produzir a biblioteca e HBC para consumi-la.

## Vida útil e limites em memio.c
memfsHandleToFile e memfsHandleAlloc (254–305) separam descritor e inode. hb_memfsDelete (322–344) retira o nome da lista e só libera o inode se uiCount chegar a zero. hb_memfsOpen (435–491) combina criação, exclusividade, truncamento e negação de escrita. hb_memfsWriteAt (604–634) rejeita descritor inválido, falta de permissão ou offset negativo, cresce a alocação em metade ou até o mínimo necessário e zera a região nova.

Diferencie seção crítica interna de bloqueio por faixa. s_fileLock e s_fileLockTest (1019–1031) delegam a funções que ignoram os argumentos e retornam HB_TRUE e zero (768–785). Flush e Commit também ignoram entradas. Criação de diretório e alteração de atributos retornam falso (852–927). Inferência: o exemplo não demonstra exclusão mútua nem durabilidade.

- [tests](tests/README.md) · Exercício de integração do driver com operações de banco e índice

Pendências diretas no TSV — nenhuma.

Subpastas sem mapa — nenhuma.

### hbmemio.hbc

Descritor de consumo para I/O de RDDs. Compõe libs com _HB_DYNPREF, hb_name e _HB_DYNSUFF. Compare o ajuste de sufixo pelo orquestrador contrib.

[Fonte · 1–3](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbc#L1-L3) · [contrib/hbmemio/hbmemio.hbp](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbp) · [contrib/make.hb](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/make.hb)

### hbmemio.hbp

Receita -hblib incremental com -w3 -es2. Nomeia a saída por hb_name e inclui o HBX e memio.c. Não declara outro HBC diretamente.

[Fonte · 1–10](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbp#L1-L10) · [contrib/hbmemio/hbmemio.hbx](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbx) · [contrib/hbmemio/memio.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/memio.c)

### hbmemio.hbx

Cabeçalho com instruções de regeneração por -hbx= (hbmk2.prg 2970, 13833). DYNAMIC HB_MEMIO pode virar EXTERNAL por comando temporário com __HBEXTREQ__ ou guarda REQUEST específica. ANNOUNCE tem guarda própria.

[Fonte · 1–30](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbx#L1-L30) · [contrib/hbmemio/memio.c](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/memio.c) · [utils/hbmk2/hbmk2.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/utils/hbmk2/hbmk2.prg)

### memio.c

Driver HB_FILE_FUNCS. s_fileAccept compara MEM: sem distinguir caixa (788–808). HB_MEMIO é símbolo vazio, o registro real ocorre no startup por hb_fileRegisterFull (1121–1180). Consulte abaixo os limites antes de reutilizar o driver.

[Fonte · 1–1187](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/memio.c#L1-L1187) · [contrib/hbmemio/hbmemio.hbx](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/hbmemio.hbx) · [contrib/hbmemio/tests/test.prg](https://github.com/harbour/core/blob/4b1fbdf964b8520ccd3a03d710512e50df682f53/contrib/hbmemio/tests/test.prg)
