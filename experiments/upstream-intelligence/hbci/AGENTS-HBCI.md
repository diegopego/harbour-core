# Usando HBCI com Codex

1. Registre `hbci version`, raiz, base de estado e perfil. Use um perfil
   explícito se houver mais de um. Confira `status --details` e atualize
   se o snapshot estiver desatualizado. Registre recusas.
2. Use `functions` ou `classes` por unidade quando ainda não souber o
   nome. Use `uses`, `callers`, `definition --at` e `references --id`
   para seguir ocorrências. Preserve as identidades opacas e o snapshot.
3. Para headers, use `includes`, `impact --header` e `pp-impact`.
   Consulte `pp-calls` para chamadas cuja origem física é indireta.
4. Diferencie associação do compilador, candidato no recorte, evidência
   de link, observação da fixture e hipótese. Uma resposta vazia mantém
   a cobertura declarada. Confirme no fonte antes de propor uma edição.
5. Mantenha a execução dinâmica restrita às fixtures distribuídas e
   solicite habilitação explícita para o ensaio. Atualização normal do
   índice não roda a aplicação. Preserve a revisão e o perfil nas
   respostas ao usuário.

[Guia de adoção](ADOPTION.md) · [Instalação e remoção](INSTALL.md)
