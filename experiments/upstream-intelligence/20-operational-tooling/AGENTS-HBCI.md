# Consultas Harbour com hbci

- Descubra `hbci` com `command -v hbci` ou tente `$HOME/.local/bin/hbci`.
  Use `hbci doctor` para confirmar o observador. Passe `--project "$PWD"`
  e, quando houver mais de um perfil, `--profile NOME` antes do comando.
  Use o `--state-dir` configurado na instalação do projeto.
- Consulte `status` antes de usar resultados como atuais. Em caso de
  `stale`, use `update` no perfil autorizado e confira as recusas.
  Use `--snapshot N` apenas para perguntas explicitamente históricas.
- Abra `definition --at ARQUIVO LINHA COLUNA` com linha e coluna em bytes
  a partir de 1. Refine homônimos por `--unit` ou pelo `--id` retornado.
  Use `references --id ID` para seguir uma declaração de variável.
- Consulte `callers --name NOME` e `callees --name NOME` com
  `--kind call` para chamadas. `uses` inclui tomadas de referência.
  Use `dependencies --unit PRG` e `impact --unit CH` para dependências.
- Leia `conclusion`, `state`, `coverage` e `diagnostics`. Uma lista vazia
  descreve o recorte observado. Candidatos públicos precisam de prova
  adicional. Uma implementação C selecionada vale para o `--build ID`
  observado. Despacho em execução e origem incompleta exigem abstenção.
- Abra `--details` ou `explain --state ESTADO` para investigar prova,
  origem ou abstenção. Ao paginar, use `next_offset` e `--expect-snapshot`.
  Leia também a declaração no fonte antes de editar. Se o índice estiver
  indisponível, use os fontes e as ferramentas oficiais disponíveis e
  explicite quais vínculos continuam em aberto.
