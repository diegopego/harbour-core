# Previsões e gabarito físico

Registrado antes de executar os compiladores experimentais. As posições
abaixo são linhas e colunas de byte a partir de 1. Intervalos publicados
usam offsets de byte a partir de 0 e excluem o fim. As previsões são
refutadas por seleção de outro objeto, ausência do elo nativo, número
diferente de ocorrências ou por comportamento público divergente. Um
erro de compilação invalida vínculos consultáveis na unidade.

| Unidade | Declarações e blocos previstos | Usos previstos |
| --- | --- | --- |
| escape | parâmetro externo `outer` 1:18, LOCAL `saved` 2:10, parâmetro próprio `own` 3:14, bloco 3:11 | `own` 3:20 R, `saved` 3:26 e 3:34 R com um descritor (insere e reutiliza), `outer` 3:42 R com outro descritor |
| siblings | STATIC de módulo `offset` 1:8, parâmetro externo `seed` 3:16, LOCAL `shared` 4:10, parâmetros próprios `same` 5:16 e 6:16, blocos 5:13 e 6:13 | `seed` 4:20 R fora, `shared` 5:23 W e 6:23 R com descritores distintos, `same` 5:33 e 6:32 R de seus blocos, `offset` 6:39 R sem captura |
| nested | LOCAL `saved` 2:10, parâmetro próprio `own` 3:19, blocos 3:11 e 3:16 | `saved` 3:25 R no bloco interno com descritor no externo, `own` 3:33 R no interno |
| outer-param | parâmetros próprios `parent` 2:14 e `own` 2:26 | acesso direto a `parent` 2:32 rejeitado com HB_COMP_ERR_OUTER_VAR, com abstenção para a unidade inteira |
| dbedit | LOCAL `lAppend` 67:23, parâmetro próprio `nRecs` 97:28, bloco 97:25 | `nRecs` 97:45 R próprio, `lAppend` 97:52 R capturado e 187:4 W fora, homônimos formais em CallUser 288:53 e Skipped 367:26/33, com usos respectivos em 295:14, 373:12 e 374:27 |

Os resultados de execução previstos para as fixtures são
`18,19;16,26;37,27;38,78;42`. As duas avaliações de Escape ocorrem após
o retorno da fábrica. A escrita de cada bloco do par deve ser vista
pelo leitor do mesmo par. A outra chamada da fábrica deve reter seu
estado independente. A renomeação troca apenas o primeiro `same` por
`arg1` na declaração e no uso da direita. Trocar os dois IDs de parâmetro
nas evidências deve causar dois erros apesar da grafia idêntica. Remover
inserção de captura deve causar abstenção para os usos dependentes.

Em alert, o gabarito do Upstream 11 exige sete vínculos de STATIC no
perfil original (quatro R, três W), ausência das oito linhas no PP sem
HB_CLP_UNDOC e a sequência RW, ?, R em 113 nos dois perfis. Os controles
de fusão de slots (09) e de junção na fixture joined (08/09) conservam
seus gabaritos publicados. A, B e C devem produzir canais públicos
idênticos em cada perfil. Retornos do PP, lexer e registros anteriores
devem coincidir em B e C, ressalvado o marcador de reutilização do
alocador de proveniência.

Controle adicional fixado antes de compilar `early.prg`: o uso de
`own` em 2:20 tem identidade física e seleção durante avaliação
antecipada. Se houver rewind, o vínculo de uso permanece em abstenção
mesmo com status 0. A fixture serve apenas para observar o descarte da
passagem. Ela não é executada.

O primeiro ensaio preservou o ID de expressão e a sequência Bison de
`CBSTART`, mas o PP herdado devolveu raiz 0 para `{` em Escape 3:11.
Antes de testar o acréscimo, a previsão é que observar o token de
operador recém-inserido e seu retorno localize a chave direta sem mudar
as sequências, os registros de proveniência existentes ou os canais
públicos. Uma chave sem origem durante a entrega deve ficar em lacuna.
