# Desenvolvimento experimental da AST

Para retomar o desenvolvimento, comece pelo [estado](STATUS.md), confira a
revisão e o perfil reais e use o [roteiro de consolidação](roadmap.md) para
escolher os controles. O [diário](identity.md) guarda decisões e reproduções.
O ponto de transferência histórico foi `61191faf32`. A retomada usa a revisão
atual, inclusive quando o diário ou o estado descrevem uma base anterior.

## Build e validação em Linux/GCC

Use uma árvore isolada da revisão em análise, sem produtos prévios. Preserve
as flags reais dos projetos. Registre GCC, Make, Bison, M4, Python e o perfil
Harbour ou de compatibilidade. A validação histórica consultada nas seções
81 e 86–90 usou Bison 3.8.2 e M4 1.4.19.

```bash
HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j4
export PATH="$PWD/bin/linux/gcc:$PATH"
export HB_AST_PARSER_DIR="$PWD/src/compiler/obj/linux/gcc"
hbtest
python3 -B tests/ast/check_native_syntax.py
python3 -B tests/ast/check_hooks.py
python3 -B tests/ast/check_transactions.py
python3 -B tests/ast/check_session.py
python3 -B tests/ast/check_index_scale.py
python3 -B tests/ast/classify_reductions.py
```

Para confrontar os observadores com o parser versionado, remova
`HB_AST_PARSER_DIR` do ambiente das suítes. Para confrontar também os
compiladores convencionais, faça outro build isolado com
`HB_REBUILD_PARSER=no`. Confira a versão dos arquivos gerados em cada revisão.
Para lacunas nas reduções, classifique regras da gramática por construção,
perfil, uso interno e recuperação de erros antes de criar uma sonda.

## Controles de integridade

- Rastreie origem física, captura, expansão, regra e destino semântico. Use
  PPO para examinar a saída e PPT para investigar as regras. Teste comandos
  de cabeçalhos que geram classes e rotinas e CHs com vários consumidores.
- Valide vínculos alterados e preservados em cópia isolada. Compare avisos,
  HRBs e comportamento quando o caso permitir. Declare limites para código
  dinâmico, ramos inativos e consumidores de fora do projeto.
- Separe consulta, prévia e aplicação. Confira a revisão e o conteúdo antes
  da escrita. Exerça falhas, recuperação, desfazimento e atualização do índice.
  A unidade de atomicidade de escrita é o arquivo.
- Compare atualizações incrementais com análises completas independentes.
  Meça preparação, atualização, consulta, prévia e escrita separadamente.
  A meta experimental histórica de 100 ms se refere à atualização incremental.

## Decisões experimentais

A instrumentação do frontend Harbour, a preferência por hooks de leitura,
a dependência do esqueleto Bison, o formato de eventos e a ordem de
consolidação descrita no roteiro são decisões históricas revisáveis. As
seções 79–81, 86–90 e 101 do diário registram a evidência e os limites de
proveniência, observação, cobertura e descarte. A seção 101 descreve a
recuperação de vínculos lexicais descartados e deixa aberta a resolução de
rotinas nessa situação. Contratos, extensões de linguagem e políticas para
código dinâmico têm trilhas próprias no roteiro.
