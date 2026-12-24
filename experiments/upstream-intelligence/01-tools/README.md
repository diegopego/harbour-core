# Spike 01 — ferramentas no Harbour oficial

[Relatório](REPORT.md) · [Base](BASE.md) · [Especificação](SPEC.md) ·
[Hipóteses e controles](EXPERIMENTS.md) · [Resultados](results/)

## Reproduzir

A partir de um checkout Git que contenha o SHA em BASE.md, rode estes
comandos no repositório. Use um nome novo a cada execução. O export fica
dentro do checkout, e o código da investigação fica em `fixtures/` e
`scripts/`. O ambiente medido foi Ubuntu x86-64 com GCC 13.3, GNU Make 4.3,
Clang/clangd 18.1.3, Python 3.12.3, ripgrep 14.1.0 e Node 24.18.0.

```sh
lab=experiments/upstream-intelligence/01-tools
control=.upstream-01-reproduction
"$lab/scripts/build.sh" "$control"
"$lab/scripts/native.sh" "$control"
python3 "$lab/scripts/clang-facts.py" "$control"
"$lab/scripts/seek-gdb.sh" "$control"
```

Para GDB é necessário que o ambiente permita depurar um processo filho.
`native.sh` também testa o comportamento de SEEK sem depurador.
Os scripts de build e execução chamam os executáveis do export. O build
requer as bibliotecas de desenvolvimento detectadas no perfil local para
reproduzir todas as receitas observadas. Consulte `$control/build.log` para
conferir as detecções de zlib, PCRE, GPM, Slang, curses e X11.

## Navegação por subprocesso

O clangd foi extraído de pacotes Ubuntu dentro do checkout com
`apt download` e `dpkg-deb -x`. A instalação local usou `clangd-18`,
`libgrpc++1.51t64`, `libgrpc29t64`, `libprotobuf32t64`,
`libabsl20220623t64`, `libprotoc32t64`, `libre2-10` e `libcares2`.
Informe o diretório de bibliotecas extraídas com `CLANGD_LIBS` quando
necessário.

Para o servidor Harbour, extraia o [código fixado do APerricone](https://github.com/APerricone/harbourCodeExtension/tree/c61f5c363f4b0ef403bbfd8b2ff21158d8be17d1)
dentro do checkout. No subdiretório `server`, execute em ambiente isolado
`npm install --omit=dev --ignore-scripts --no-audit --no-fund`. O servidor
é iniciado diretamente do `src/main.js`. Os quatro argumentos abaixo são
o controle existente e os caminhos para clangd, node e o servidor Harbour.

```sh
"$lab/scripts/navigate.sh" "$control" /caminho/clangd /caminho/node /caminho/server/src/main.js
python3 "$lab/scripts/evidence.py" "$control"
```

A execução escreve as respostas de LSP e logs no controle. Cada perfil C
tem seu próprio banco de receitas e cache. A ponte Node implementa o
transporte IPC que o servidor espera. As posições de entrada estão em
`scripts/lsp.py`.

## Sonda Serena

Instale `serena-agent` com `uv tool install` usando as variáveis
`UV_CACHE_DIR`, `UV_TOOL_DIR`, `UV_TOOL_BIN_DIR` e HOME em diretórios
temporários do checkout. Foi usado
[Serena no SHA 4ae5e870](https://github.com/oraios/serena/tree/4ae5e870e05804d7c05f296f199848061670bbcf)
com MCP SDK 2.2.0. No HOME isolado, configure `ls_specific_settings.cpp.ls_path`
em `.serena/serena_config.yml` com o mesmo clangd da prova direta.
Para ativar o projeto, instale o banco ST na raiz do export e gere o projeto C.

```sh
cp "$control/st/compile_commands.json" "$control/source/compile_commands.json"
serena project create --name harbour-official --language cpp "$control/source"
python-do-ambiente-serena "$lab/scripts/serena-probe.py" /caminho/serena "$control/source"
```

Use o Python do ambiente Serena para acessar o SDK MCP. O script sobe o
servidor por HTTP no loopback, desativa telemetria e encerra o processo ao
concluir. Mantenha HOME isolado também nessas duas chamadas. Se clangd
veio de um pacote extraído, passe o diretório de bibliotecas em
`LD_LIBRARY_PATH` ao iniciar a sonda.
