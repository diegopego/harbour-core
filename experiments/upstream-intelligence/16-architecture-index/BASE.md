# Base e proveniência

- Base do spike e ponta publicada de `experiment/upstream-15-harbour-c` em `bb244415ac1c891d560bb60d8b78187621634937`, conferida no fork por `git ls-remote`.
- Ancestral comum com `upstream/master` em `4b1fbdf964b8520ccd3a03d710512e50df682f53`. O diff entre as duas revisões tem 351 caminhos de experimentos e `SPIKE-MAIN.md`. O Core e os cabeçalhos versionados são iguais. [Revisão oficial](https://github.com/harbour/core/commit/4b1fbdf964b8520ccd3a03d710512e50df682f53)
- O checkout inicial tinha a atualização local de Diego em `SPIKE-MAIN.md` e índice Git sem staging. O arquivo `AGENTS.md` não existia na base, nos ancestrais de diretório ou na configuração local disponível. A versão histórica `abd5f5de3a:AGENTS.md` foi lida como contexto de trabalho.
- Configuração declarada pelo operador **GPT-6.2 Sol · Reasoning effort Medium · Speed Standard · sem subagentes**. A execução utilizou uma sessão e zero subagentes. Os rótulos de modelo, esforço e velocidade foram informados por Diego.
- Nenhuma compilação ou execução Harbour foi realizada no 16. Os limites da proveniência do build anterior incluem binários, cabeçalhos gerados, bibliotecas instaladas, flags e ambiente. Os adaptadores registram os manifestos publicados e distinguem os hashes das revisões fonte dos hashes dos produtos de build.
- O 11 identifica os insumos por `build.inputs_sha256`; 12–14 também publicam `core`; 15 separa `environment.core`, `observer`, `objects`, `archives`, `links` e bibliotecas preexistentes. Os `repeat.json` são a origem dos hashes das publicações descomprimidas. O teste do 16 verifica esses hashes, os selos disponíveis por coleta e as versões dos arquivos.
- Publicação autorizada em `refs/heads/experiment/upstream-16-architecture-index` via `origin`. O destino efetivo é `https://github.com/diegopego/harbour-core.git`. O remoto `upstream` corresponde a `harbour/core`.

```sh
git merge-base bb244415ac1c891d560bb60d8b78187621634937 \
  4b1fbdf964b8520ccd3a03d710512e50df682f53
git diff --stat 4b1fbdf964b8520ccd3a03d710512e50df682f53 \
  bb244415ac1c891d560bb60d8b78187621634937 -- src include
cmp SPIKE-MAIN.md experiments/upstream-intelligence/16-architecture-index/SPEC.md
```
