# Base da revisão após N4

Em 2026-12-29 (America/Bahia, UTC−03), na raiz de diegopego/harbour-core,
`git status --short --branch` mostrou experiment/hbci-native-call-relations
limpo. HEAD, a ponta local desse branch e
`git ls-remote origin refs/heads/experiment/hbci-native-call-relations`
coincidiram em **c8f9aa4d727a100aa22bc17f41a1189dee4a44f6** (N4.5).
A primeira consulta falhou por DNS no sandbox. A repetição autorizada
consultou https://github.com/diegopego/harbour-core.git.
`git merge-base --is-ancestor b77765113f7c5b03992778fe8b353a734fb3b2a9 HEAD`
retornou 0. Branch local novo via `git switch -c review/hbci-post-n4`.
Sem mudanças de produto, push ou execução de aplicações.

## Ambiente observado

- Linux x86_64, Python 3.12.3, SQLite 3.45.1, Git 2.43.0, GCC 13.3.0,
  bubblewrap 0.9.0. hbmk2 do checkout 3.2.1dev (r2026-12-11 02:04).
- Core oficial 4b1fbdf964b8520ccd3a03d710512e50df682f53, objeto local
  e compiler_revision de `hbci version`. HBCI 0.13.0, ABI emitida e legível 15,
  release inicial 21de94dfc48f36b85954794c. Harbour observado 3.2.1dev
  (r2612232314), SHA-256 a00606a2d213a786b56e5350c9c34a048d7ec500f00cd514fc491dc9465fb236.
- Instalação de fonte em prefixo novo, estado externo, HOME e TMPDIR privados
  em /tmp, umask 077. Sem relaxar o isolamento da prévia. Executados os
  clientes de processo e ferramentas de compilação e análise. Sem VM de
  aplicação. Nenhuma receita ampla do checkout ou indexação do mapa.
- Perfil direto, modo 0, por projeto sal (peso.prg, include local, warnings 1)
  e mar (cais.prg e guia.prg). Perfil uma no checkout restrito a
  src/rtl/libname.prg, modo 0. Complemento em extra (direto, modo 0)
  e mar (build, mar.hbp via hbmk2 do checkout com include do Core).
- Modelo, identificador de sessão e autoria de trabalhos anteriores desconhecidos.
  A data é a do ambiente. Não há atestado externo da cronologia dos arquivos.

[Ensaio e limites](R1.md) · [Comandos](R1/replay.sh)
